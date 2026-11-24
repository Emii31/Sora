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
    assert phone.delete(url, headers=paired, **wifi).status_code == 404
    assert laptop.delete("/api/pairing/devices/" + credential["device_id"], headers=owner).status_code == 204
    assert phone.get(url, headers=paired, **wifi).status_code == 401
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
