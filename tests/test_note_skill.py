from concurrent.futures import ThreadPoolExecutor
from contextlib import closing, contextmanager
import sqlite3
from threading import Barrier
from uuid import uuid4

import pytest

import auth
from test_shared_memory_backend import bearer, shared_backend  # noqa: F401

PATH = "/api/skill-proposals"
PROPOSAL = {"schema_version": 1, "skill_id": "packing-note", "name": "Save packing checklist",
            "description": "Save my supplied packing items as a note.", "capability": "notes.checklist",
            "settings": {"title": "Packing", "heading": "For the trip"}}


@pytest.fixture
def setup(shared_backend, tmp_path):
    client = shared_backend.test_client()
    account = auth.get_or_create_local_single_device_user()
    return client, bearer(account), tmp_path / "users" / account["user_id"]


def propose(client, owner, approve=True, proposal=None):
    response = client.post(PATH, headers=owner, json=proposal or PROPOSAL)
    assert response.status_code == 201
    row = response.json
    if approve:
        assert client.post(f"{PATH}/{row['skill_id']}/{row['version']}/approve", headers=owner,
            json={"digest": row["digest"], "confirm": True}).status_code == 200
    return row


def run(client, owner, proposal, request_id, text="Tea\nCharger"):
    return client.post(f"{PATH}/{proposal['skill_id']}/{proposal['version']}/run", headers=owner,
                       json={"digest": proposal["digest"], "text": text, "request_id": request_id})


def test_preview_and_pending_version_never_write_notes(setup):
    client, owner, directory = setup
    row = propose(client, owner, approve=False)
    preview = client.get(PATH + "/packing-note/1/preview", headers=owner).json
    assert preview["side_effects"] == ["personal_note.create"] and preview["note_title"] == "Packing"
    assert run(client, owner, row, str(uuid4())).status_code == 409
    assert not (directory / "personal_notes.sqlite3").exists()


def test_approved_skill_saves_one_real_note_and_retry_preserves_owner_edits_and_deletion(setup):
    client, owner, directory = setup
    row = propose(client, owner)
    invocation = str(uuid4())
    response = run(client, owner, row, invocation)
    assert response.status_code == 200 and response.cache_control.no_store
    first = response.json
    assert first["outcome"] == "created" and first["replayed"] is False
    note = first["note"]
    assert note["title"] == "Packing" and note["content"] == first["markdown"]
    retry = run(client, owner, row, invocation).json
    assert retry["note"] == note and retry["replayed"] is True
    assert len(client.get("/api/notes", headers=owner).json["notes"]) == 1
    url = "/api/notes/" + note["id"]
    assert client.put(url, headers=owner, json={"title": "My edits", "content": "Keep this", "revision": 1}).status_code == 200
    assert run(client, owner, row, invocation).json["note"]["content"] == "Keep this"
    assert client.delete(url, headers=owner, query_string={"revision": 2}).status_code == 204
    replay = run(client, owner, row, invocation).json
    assert replay["note"] is None and replay["outcome"] == "note_deleted"
    assert client.get("/api/notes", headers=owner).json["notes"] == []


def test_request_id_cannot_be_rebound_and_disabled_skill_cannot_run_or_replay(setup):
    client, owner, directory = setup
    row = propose(client, owner)
    invocation = str(uuid4())
    assert run(client, owner, row, invocation).status_code == 200
    assert run(client, owner, row, invocation, "Different input").status_code == 409
    assert client.put(PATH + "/packing-note/control", headers=owner,
        json={"mode": "disabled", "revision": 0, "confirm": True}).status_code == 200
    assert run(client, owner, row, invocation).status_code == 409
    assert run(client, owner, row, str(uuid4())).status_code == 409
    assert len(client.get("/api/notes", headers=owner).json["notes"]) == 1


@pytest.mark.parametrize("request_id", [None, "", "not-a-uuid", 1, True, {}])
def test_invalid_request_id_creates_no_note(setup, request_id):
    client, owner, directory = setup
    row = propose(client, owner)
    assert run(client, owner, row, request_id).status_code == 400
    assert client.get("/api/notes", headers=owner).json["notes"] == []


def test_note_and_invocation_rollback_together_on_storage_failure(setup):
    client, owner, directory = setup
    row = propose(client, owner)
    assert run(client, owner, row, str(uuid4())).status_code == 200  # Initialize the execution ledger.
    database = directory / "skill_proposals.sqlite3"
    with closing(sqlite3.connect(database)) as conn, conn:
        conn.execute("CREATE TRIGGER fail_note_run BEFORE INSERT ON note_skill_runs BEGIN SELECT RAISE(ABORT, 'private storage error'); END")
    invocation = str(uuid4())
    failed = run(client, owner, row, invocation)
    assert failed.status_code == 503 and "private storage error" not in failed.get_data(as_text=True)
    assert len(client.get("/api/notes", headers=owner).json["notes"]) == 1
    with closing(sqlite3.connect(database)) as conn, conn:
        assert conn.execute("SELECT COUNT(*) FROM note_skill_runs WHERE request_id=?", (invocation,)).fetchone()[0] == 0
        conn.execute("DROP TRIGGER fail_note_run")
    assert run(client, owner, row, invocation).json["outcome"] == "created"
    assert len(client.get("/api/notes", headers=owner).json["notes"]) == 2


def test_concurrent_identical_invocations_write_one_note(shared_backend, setup):
    client, owner, directory = setup
    row = propose(client, owner)
    invocation = str(uuid4())
    # Initialize schemas, not the invocation being tested.
    client.get("/api/notes", headers=owner)
    barrier = Barrier(2)
    def execute(_):
        worker = shared_backend.test_client()
        barrier.wait(timeout=5)
        response = run(worker, owner, row, invocation)
        assert response.status_code == 200
        return response.json
    with ThreadPoolExecutor(2) as workers:
        replies = list(workers.map(execute, range(2)))
    assert replies[0]["note_id"] == replies[1]["note_id"]
    assert sorted(reply["replayed"] for reply in replies) == [False, True]
    assert len(client.get("/api/notes", headers=owner).json["notes"]) == 1


def test_selected_version_policy_and_unicode_input(setup):
    client, owner, directory = setup
    one = propose(client, owner)
    two = propose(client, owner, proposal={**PROPOSAL, "settings": {"title": "New title"}})
    assert client.put(PATH + "/packing-note/control", headers=owner, json={"mode": "selected", "confirm": True,
        "revision": 0, "version": 2, "digest": two["digest"]}).status_code == 200
    assert run(client, owner, one, str(uuid4())).status_code == 409
    result = run(client, owner, two, str(uuid4()), "চা\n<charger>").json
    assert "চা" in result["note"]["content"] and "\\<charger\\>" in result["note"]["content"]


def test_wal_configuration_fails_closed_instead_of_claiming_atomic_execution(setup):
    client, owner, directory = setup
    row = propose(client, owner)
    client.get("/api/notes", headers=owner)
    with closing(sqlite3.connect(directory / "personal_notes.sqlite3")) as conn:
        assert conn.execute("PRAGMA journal_mode=WAL").fetchone()[0] == "wal"
    assert run(client, owner, row, str(uuid4())).status_code == 409
    assert client.get("/api/notes", headers=owner).json["notes"] == []


def test_disablement_between_validation_and_write_is_rechecked(setup, monkeypatch):
    import notes_api
    client, owner, directory = setup
    row = propose(client, owner)
    original = notes_api._notes_db
    @contextmanager
    def initialize_then_disable():
        with original() as connection:
            yield connection
        assert client.put(PATH + "/packing-note/control", headers=owner,
            json={"mode": "disabled", "confirm": True, "revision": 0}).status_code == 200
    monkeypatch.setattr(notes_api, "_notes_db", initialize_then_disable)
    assert run(client, owner, row, str(uuid4())).status_code == 409
    monkeypatch.setattr(notes_api, "_notes_db", original)
    assert client.get("/api/notes", headers=owner).json["notes"] == []


@pytest.mark.parametrize("change", [{"capability": []}, {"settings": {"title": ""}},
                                    {"settings": {"title": "Note", "command": "something"}}])
def test_note_proposal_accepts_only_bounded_declarative_settings(setup, change):
    client, owner, directory = setup
    assert client.post(PATH, headers=owner, json={**PROPOSAL, **change}).status_code == 400
