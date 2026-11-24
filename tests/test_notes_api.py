from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import sqlite3
from threading import Barrier
from uuid import uuid4

import pytest
from werkzeug.test import Client
from werkzeug.wrappers import Response

import auth
from scripts.serve_private_pairing import wifi_app
from test_shared_memory_backend import bearer, shared_backend, sign_in  # noqa: F401


def test_notes_share_only_the_paired_account_and_access_ends_after_revocation(shared_backend, monkeypatch):
    monkeypatch.setenv("SORA_LOCAL_PAIRING", "1")
    laptop = shared_backend.test_client()
    owner = bearer(auth.get_or_create_local_single_device_user())
    guest_code, = auth.generate_invitation_codes(1, ip="192.0.2.10")
    guest = bearer(sign_in(laptop, guest_code))
    phone = Client(wifi_app(shared_backend), Response)
    wifi = {"base_url": "https://192.168.1.2", "environ_overrides": {"REMOTE_ADDR": "192.168.1.3"}}
    code = laptop.post("/api/pairing/code", headers=owner).json["code"]
    credential = phone.post("/api/pairing/redeem", json={"code": code}, **wifi).json
    paired = bearer(credential)

    assert phone.get("/api/notes", headers=owner, **wifi).status_code == 401
    assert laptop.get("/api/notes", query_string={"token": owner["Authorization"][7:]}).status_code == 401
    response = phone.post("/api/notes", json={"title": " Groceries ", "content": "Rice\nচা\n"},
                          headers=paired, **wifi)
    assert response.status_code == 201 and response.cache_control.no_store
    note = response.json
    assert note["title"] == "Groceries" and note["content"] == "Rice\nচা\n"
    url = "/api/notes/" + note["id"]
    assert laptop.get(url, headers=owner).json == note
    assert laptop.get(url, headers=guest).status_code == 404
    assert laptop.get("/api/notes", headers=guest).json["notes"] == []
    assert phone.get("/api/notes", headers=paired, **wifi).json == {
        "notes": [{key: note[key] for key in ("id", "title", "created_at")}], "next_offset": None,
    }
    assert phone.delete(url, headers=paired, **wifi).status_code == 400
    edited = {"title": "Updated", "content": "Tea and rice", "revision": note["revision"]}
    assert laptop.put(url, headers=guest, json=edited).status_code == 404
    assert laptop.delete(url, headers=guest, query_string={"revision": note["revision"]}).status_code == 404
    assert laptop.delete("/api/pairing/devices/" + credential["device_id"], headers=owner).status_code == 204
    assert phone.get(url, headers=paired, **wifi).status_code == 401
    assert phone.put(url, headers=paired, json=edited, **wifi).status_code == 401
    assert phone.delete(url, headers=paired, query_string={"revision": note["revision"]}, **wifi).status_code == 401
    assert laptop.get(url, headers=owner).json == note


@pytest.mark.parametrize(("kwargs", "status"), [
    ({"json": []}, 400),
    ({"json": {"title": "line\nbreak", "content": "text"}}, 400),
    ({"json": {"title": "Title", "content": " "}}, 400),
    ({"json": {"title": "Title", "content": "\ud800"}}, 400),
    ({"json": {"title": "Title", "content": "a" * 10001}}, 400),
    ({"data": b"x" * (128 * 1024 + 1), "content_type": "application/json"}, 413),
    ({"data": "text", "content_type": "text/plain"}, 415),
])
def test_invalid_notes_never_create_a_record(shared_backend, kwargs, status):
    client = shared_backend.test_client()
    headers = bearer(auth.get_or_create_local_single_device_user())
    assert client.post("/api/notes", headers=headers, **kwargs).status_code == status
    assert client.get("/api/notes", headers=headers).json == {"notes": [], "next_offset": None}


def test_note_list_paginates_newest_first(shared_backend, monkeypatch):
    import notes_api

    monkeypatch.setattr(notes_api, "PAGE_SIZE", 2)
    client = shared_backend.test_client()
    headers = bearer(auth.get_or_create_local_single_device_user())
    created = [client.post("/api/notes", headers=headers, json={"title": str(i), "content": "Test"}).json["id"]
               for i in range(3)]
    first = client.get("/api/notes", headers=headers).json
    second = client.get("/api/notes", headers=headers, query_string={"offset": first["next_offset"]}).json
    assert [note["id"] for note in first["notes"]] == created[:0:-1]
    assert [note["id"] for note in second["notes"]] == created[:1]
    assert second["next_offset"] is None
    assert client.get("/api/notes?offset=-1", headers=headers).status_code == 400


def test_legacy_note_can_be_edited_and_only_current_revision_can_delete(shared_backend, tmp_path):
    client = shared_backend.test_client()
    account = auth.get_or_create_local_single_device_user()
    headers = bearer(account)
    database = tmp_path / "users" / account["user_id"] / "personal_notes.sqlite3"
    note_id = str(uuid4())
    with closing(sqlite3.connect(database)) as conn, conn:
        conn.execute("""CREATE TABLE notes (
            id TEXT PRIMARY KEY NOT NULL, title TEXT NOT NULL,
            content TEXT NOT NULL, created_at TEXT NOT NULL
        )""")
        conn.execute("INSERT INTO notes VALUES (?, ?, ?, ?)",
                     (note_id, "Old", "Original\nচা\n", "2026-11-24T00:00:00+00:00"))

    url = "/api/notes/" + note_id
    original = client.get(url, headers=headers).json
    assert original["revision"] == 1 and original["content"] == "Original\nচা\n"
    edited = {"title": "New", "content": "Updated\n", "revision": 1}
    assert client.put(url, headers=headers, json={**edited, "revision": True}).status_code == 400
    response = client.put(url, headers=headers, json=edited)
    assert response.status_code == 200
    assert response.json == {**original, **edited, "revision": 2}
    assert client.put(url, headers=headers, json=edited).status_code == 409
    assert client.delete(url, headers=headers, query_string={"revision": 1}).status_code == 409
    assert client.get(url, headers=headers).json == response.json
    assert client.delete(url, headers=headers, query_string={"revision": 2}).status_code == 204
    assert client.get(url, headers=headers).status_code == 404
    assert client.delete(url, headers=headers, query_string={"revision": 2}).status_code == 404
    assert client.get("/api/notes", headers=headers).json["notes"] == []


def test_simultaneous_edits_have_one_winner(shared_backend):
    client = shared_backend.test_client()
    headers = bearer(auth.get_or_create_local_single_device_user())
    original = client.post("/api/notes", headers=headers, json={"title": "Note", "content": "Original"}).json
    url = "/api/notes/" + original["id"]
    start = Barrier(2, timeout=5)

    def edit(content):
        worker = shared_backend.test_client()
        start.wait()
        response = worker.put(url, headers=headers, json={"title": "Note", "content": content, "revision": 1})
        return response.status_code, response.json

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = sorted(executor.map(edit, ("First edit", "Second edit")))
    assert [code for code, _ in results] == [200, 409]
    assert client.get(url, headers=headers).json == results[0][1]
