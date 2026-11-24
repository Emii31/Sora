from io import BytesIO

from werkzeug.test import Client
from werkzeug.wrappers import Response

import app
import auth
import core
from scripts.serve_private_pairing import wifi_app
from test_shared_memory_backend import bearer, shared_backend  # noqa: F401


def test_note_commands_share_store_without_entering_model_or_history(shared_backend, monkeypatch):
    monkeypatch.setenv("SORA_LOCAL_PAIRING", "1")
    laptop = shared_backend.test_client()
    owner = bearer(auth.get_or_create_local_single_device_user())
    phone = Client(wifi_app(shared_backend), Response)
    wifi = {"base_url": "https://192.168.1.2", "environ_overrides": {"REMOTE_ADDR": "192.168.1.3"}}
    code = laptop.post("/api/pairing/code", headers=owner).json["code"]
    credential = phone.post("/api/pairing/redeem", json={"code": code}, **wifi).json
    paired = bearer(credential)

    def fail(*args, **kwargs):
        raise AssertionError("A note command reached the conversation model")

    monkeypatch.setattr(core, "receive_chat_message", fail)
    monkeypatch.setattr(core, "chat_with_companion", fail)
    added = phone.post("/api/chat", headers=paired, **wifi,
                       json={"text": "/note add Shopping list\nRice\nচা\n"})
    assert added.status_code == 200
    assert added.json["kind"] == "note_command"
    original = added.json["note"]
    assert original["content"] == "Rice\nচা\n"
    note_id = original["id"]
    url = "/api/notes/" + note_id
    assert laptop.get(url, headers=owner).json == original
    read = laptop.post("/api/chat", headers=owner, json={"text": f"/note read {note_id}", "sync": True})
    assert read.json["note"] == original
    listed = laptop.post("/api/chat", headers=owner, json={"text": "/note list"}).json
    assert [row["id"] for row in listed["notes"]] == [note_id]
    assert laptop.put(url, headers=owner,
                      json={"title": "Shopping", "content": "From laptop", "revision": 1}).status_code == 200
    assert phone.post("/api/chat", headers=paired, **wifi,
                      json={"text": f"/note delete {note_id} 1"}).status_code == 409
    edited = phone.post("/api/chat", headers=paired, **wifi,
                        json={"text": f"/note edit {note_id} 2 Shopping\nFrom phone"}).json["note"]
    assert edited["revision"] == 3 and laptop.get(url, headers=owner).json == edited
    assert phone.post("/api/chat", headers=paired, **wifi,
                      json={"text": f"/note delete {note_id} 3"}).status_code == 200
    assert laptop.get(url, headers=owner).status_code == 404
    assert laptop.get("/api/chat/history", headers=owner).json == []
    assert laptop.delete("/api/pairing/devices/" + credential["device_id"], headers=owner).status_code == 204
    assert phone.post("/api/chat", headers=paired, **wifi, json={"text": "/note list"}).status_code == 401


def test_note_command_rejects_attachments_and_never_forwards_from_remote_launcher(shared_backend, monkeypatch):
    client = shared_backend.test_client()
    owner = bearer(auth.get_or_create_local_single_device_user())
    text = "/note add Private\nExample"
    attachment = client.post("/api/chat", headers=owner,
                             data={"text": text, "image": (BytesIO(b"test"), "test.png")})
    assert attachment.status_code == 400 and attachment.json["kind"] == "note_command"
    assert client.post("/api/chat", headers=owner, json={"text": "/note add Private"}).status_code == 400
    assert client.post("/api/chat", headers=owner, json={"text": "/note"}).json["kind"] == "note_command"
    assert client.get("/api/notes", headers=owner).json["notes"] == []

    monkeypatch.setattr(app, "_is_client_mode", True)
    monkeypatch.setattr(app, "_client_mode_config", {"mode": "remote"})

    def fail(*args, **kwargs):
        raise AssertionError("A note command was forwarded")

    monkeypatch.setattr(app, "_forward_chat_to_vps", fail)
    for sync in (True, False):
        response = client.post("/api/chat", headers=owner, json={"text": text, "sync": sync})
        assert response.status_code == 400 and response.json["kind"] == "note_command"
    assert client.get("/api/notes", headers=owner).json["notes"] == []


def test_text_that_mentions_notes_uses_normal_chat(shared_backend, monkeypatch):
    client = shared_backend.test_client()
    owner = bearer(auth.get_or_create_local_single_device_user())
    monkeypatch.setattr(core, "receive_chat_message",
                        lambda text, **kw: {"queued_text": text, "device_id": kw["device_id"]})
    monkeypatch.setattr(core, "chat_with_companion", lambda text: {"reply": text})
    message = "What does /note list do?"
    queued = client.post("/api/chat", headers={**owner, "X-Device-Id": "test"}, json={"text": message})
    assert queued.json == {"queued_text": message, "device_id": "test"}
    assert client.post("/api/chat", headers=owner, json={"text": message, "sync": True}).json == {"reply": message}
