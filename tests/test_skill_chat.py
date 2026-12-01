from io import BytesIO
from uuid import uuid4

import pytest
from werkzeug.test import Client
from werkzeug.wrappers import Response

import auth
from scripts.serve_private_pairing import wifi_app
from test_shared_memory_backend import bearer, shared_backend, sign_in  # noqa: F401
from test_note_skill import PROPOSAL


@pytest.fixture
def setup(shared_backend):
    client = shared_backend.test_client()
    owner = bearer(auth.get_or_create_local_single_device_user())
    proposal = client.post("/api/skill-proposals", headers=owner, json=PROPOSAL).json
    return client, owner, proposal


def approve(client, owner, proposal):
    assert client.post("/api/skill-proposals/packing-note/1/approve", headers=owner,
        json={"confirm": True, "digest": proposal["digest"]}).status_code == 200


def chat(client, owner, text, **body):
    return client.post("/api/chat", headers=owner, json={"text": text, **body})


def test_chat_run_uses_reviewed_executor_without_model_or_chat_history(setup, monkeypatch):
    import core
    client, owner, proposal = setup
    def fail(*args, **kwargs):
        raise AssertionError("Explicit skill command reached the conversation model")
    monkeypatch.setattr(core, "receive_chat_message", fail)
    monkeypatch.setattr(core, "chat_with_companion", fail)
    assert chat(client, owner, "/skill").status_code == 200
    assert chat(client, owner, "/skill list").json["proposals"][0]["skill_id"] == "packing-note"
    assert chat(client, owner, "/skill read packing-note 1").json["proposal"]["status"] == "pending"
    preview = chat(client, owner, "/skill preview packing-note 1").json
    assert preview["preview"]["side_effects"] == ["personal_note.create"]
    invocation = str(uuid4())
    command = f"/skill run packing-note 1 {proposal['digest']} {invocation}\nTea\nCharger\n"
    assert chat(client, owner, command).status_code == 409
    assert chat(client, owner, f"/skill approve packing-note 1 {proposal['digest']}").status_code == 400
    assert client.get("/api/notes", headers=owner).json["notes"] == []
    approve(client, owner, proposal)
    response = chat(client, owner, command, sync=True)
    assert response.status_code == 200 and response.cache_control.no_store
    assert response.json["kind"] == "skill_command"
    execution = response.json["execution"]
    assert execution["outcome"] == "created" and "Saved" in response.json["reply"]
    # Cross-entry retry is identical to the owner API invocation.
    duplicate = client.post("/api/skill-proposals/packing-note/1/run", headers=owner,
        json={"digest": proposal["digest"], "request_id": invocation, "text": "Tea\nCharger\n"}).json
    assert duplicate["note_id"] == execution["note_id"] and duplicate["replayed"] is True
    assert chat(client, owner, command).json["execution"]["replayed"] is True
    assert len(client.get("/api/notes", headers=owner).json["notes"]) == 1
    assert client.delete("/api/notes/" + execution["note_id"], headers=owner, query_string={"revision": 1}).status_code == 204
    replay = chat(client, owner, command).json
    assert replay["execution"]["outcome"] == "note_deleted" and "did not create" in replay["reply"]
    assert client.get("/api/chat/history", headers=owner).json == []


def test_paired_phone_guest_query_token_and_private_listener_cannot_gain_skill_authority(shared_backend, setup, monkeypatch):
    monkeypatch.setenv("SORA_LOCAL_PAIRING", "1")
    client, owner, proposal = setup
    approve(client, owner, proposal)
    account = auth.get_or_create_local_single_device_user()
    guest = bearer(sign_in(client, auth.generate_invitation_codes(1)[0]))
    wifi = Client(wifi_app(shared_backend), Response)
    secure = {"base_url": "https://192.168.1.2", "environ_overrides": {"REMOTE_ADDR": "192.168.1.3"}}
    code = client.post("/api/pairing/code", headers=owner).json["code"]
    phone = bearer(wifi.post("/api/pairing/redeem", json={"code": code}, **secure).json)
    command = f"/skill run packing-note 1 {proposal['digest']} {uuid4()}\nPrivate task"
    assert chat(client, guest, command).status_code == 403
    assert chat(client, phone, command).status_code == 403
    assert wifi.post("/api/chat", headers=phone, json={"text": command}, **secure).status_code == 403
    assert client.post("/api/chat", query_string={"token": account["token"]}, json={"text": command}).status_code == 403
    assert client.get("/api/notes", headers=owner).json["notes"] == []


def test_attachments_and_remote_launcher_are_not_forwarded_or_executed(setup, monkeypatch):
    import app
    client, owner, proposal = setup
    approve(client, owner, proposal)
    command = f"/skill run packing-note 1 {proposal['digest']} {uuid4()}\nTea"
    assert client.post("/api/chat", headers=owner,
        data={"text": command, "image": (BytesIO(b"example"), "example.png")}).status_code == 400
    monkeypatch.setattr(app, "_is_client_mode", True)
    monkeypatch.setattr(app, "_client_mode_config", {"mode": "remote"})
    def fail(*args, **kwargs):
        raise AssertionError("Skill command forwarded to a remote server")
    monkeypatch.setattr(app, "_forward_chat_to_vps", fail)
    assert chat(client, owner, command).status_code == 400
    assert client.get("/api/notes", headers=owner).json["notes"] == []


def test_disabled_control_and_missing_request_id_are_enforced(setup):
    client, owner, proposal = setup
    approve(client, owner, proposal)
    assert chat(client, owner, f"/skill run packing-note 1 {proposal['digest']}\nTea").status_code == 400
    assert client.put("/api/skill-proposals/packing-note/control", headers=owner,
        json={"mode": "disabled", "revision": 0, "confirm": True}).status_code == 200
    assert chat(client, owner, "/skill read packing-note 1").json["control"]["mode"] == "disabled"
    assert chat(client, owner, f"/skill run packing-note 1 {proposal['digest']} {uuid4()}\nTea").status_code == 409
    assert client.get("/api/notes", headers=owner).json["notes"] == []


def test_ordinary_mentions_follow_normal_chat(setup, monkeypatch):
    import core
    client, owner, proposal = setup
    monkeypatch.setattr(core, "receive_chat_message", lambda text, **kwargs: {"text": text})
    message = "What does /skill preview do?"
    assert chat(client, owner, message).json == {"text": message}


@pytest.mark.parametrize("command,status", [
    ("/skill list -1", 400), ("/skill run ../../file 1 a\nText", 400),
    ("/skill read packing-note 0", 404), ("/skill preview missing 1", 404),
    ("/skill list\nUnwanted data", 400), ("/skill run packing-note 1 short invalid\nText", 400),
    ("/skill " + "x" * 65537, 413),
])
def test_malformed_commands_do_not_write(setup, command, status):
    client, owner, proposal = setup
    assert chat(client, owner, command).status_code == status
    assert client.get("/api/notes", headers=owner).json["notes"] == []
