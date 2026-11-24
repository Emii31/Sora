from io import BytesIO

import pytest
from werkzeug.test import Client
from werkzeug.wrappers import Response

import app
import auth
import core
import phone_drafts
from scripts.serve_private_pairing import wifi_app
from test_shared_memory_backend import bearer, shared_backend  # noqa: F401


@pytest.fixture
def draft_devices(shared_backend, monkeypatch):
    monkeypatch.setenv("SORA_LOCAL_PAIRING", "1")
    monkeypatch.setattr(phone_drafts, "_pending", {})
    laptop = shared_backend.test_client()
    owner = bearer(auth.get_or_create_local_single_device_user())
    phone = Client(wifi_app(shared_backend), Response)
    wifi = {"base_url": "https://192.168.1.2", "environ_overrides": {"REMOTE_ADDR": "192.168.1.3"}}
    credentials = []
    for name in ("First phone", "Second phone"):
        code = laptop.post("/api/pairing/code", headers=owner).json["code"]
        paired = phone.post("/api/pairing/redeem", json={"code": code, "name": name}, **wifi)
        assert paired.status_code == 201
        credentials.append(paired.json)
    return laptop, owner, phone, wifi, credentials


def test_only_addressed_phone_can_review_or_dismiss_a_draft(draft_devices):
    laptop, owner, phone, wifi, (addressed, other) = draft_devices
    path = "/api/phone-drafts"
    call = {"kind": "call", "device_id": addressed["device_id"], "number": "+1 (202) 555-0100"}
    sms = {"kind": "sms", "device_id": addressed["device_id"], "number": "+12025550100", "message": "Tea\nচা\n"}
    assert laptop.post(path, headers=owner, json={**call, "device_id": "f" * 32}).status_code == 404
    assert laptop.post(path, headers=owner, json=call, **wifi).status_code == 403
    assert phone.post(path, headers=bearer(addressed), json=call, **wifi).status_code == 404
    assert phone.get(path, headers=owner, **wifi).status_code == 401
    first = laptop.post(path, headers=owner, json=call)
    second = laptop.post(path, headers=owner, json=sms)
    assert first.status_code == second.status_code == 201
    assert first.cache_control.no_store
    first_id = first.json["id"]
    assert phone.get(path, headers=bearer(other), **wifi).json == {"drafts": []}
    assert phone.delete(path + "/" + first_id, headers=bearer(other), **wifi).status_code == 404
    assert laptop.get(path, headers=owner).status_code == 403
    assert phone.get(path, headers=bearer(addressed), **wifi).json["drafts"] == [
        {**first.json, "kind": "call", "number": "+12025550100"},
        {**second.json, "kind": "sms", "number": "+12025550100", "message": "Tea\nচা\n"},
    ]
    assert phone.delete(path + "/" + first_id, headers=bearer(addressed), **wifi).status_code == 204
    assert phone.delete(path + "/" + first_id, headers=bearer(addressed), **wifi).status_code == 404
    assert laptop.delete("/api/pairing/devices/" + addressed["device_id"], headers=owner).status_code == 204
    assert phone.get(path, headers=bearer(addressed), **wifi).status_code == 401
    assert len(phone_drafts._pending) == 0
    assert laptop.get("/api/chat/history", headers=owner).json == []


def test_drafts_expire_and_pending_queue_is_bounded(draft_devices, monkeypatch):
    laptop, owner, phone, wifi, (addressed, _) = draft_devices
    now = 1000
    monkeypatch.setattr(phone_drafts.time, "time", lambda: now)
    monkeypatch.setattr(phone_drafts, "MAX_PENDING_PER_PHONE", 1)
    path = "/api/phone-drafts"
    call = {"kind": "call", "device_id": addressed["device_id"], "number": "+12025550100"}
    first = laptop.post(path, headers=owner, json=call)
    assert first.status_code == 201
    assert first.json["expires_at"] == now + 300
    assert laptop.post(path, headers=owner, json=call).status_code == 429
    now = first.json["expires_at"]
    assert phone.get(path, headers=bearer(addressed), **wifi).json == {"drafts": []}
    assert laptop.post(path, headers=owner, json=call).status_code == 201


@pytest.mark.parametrize("overrides", [
    {"number": "tel:+12025550100"}, {"number": "123,456"}, {"number": "*99#"},
    {"kind": "send"}, {"kind": "sms"}, {"kind": "sms", "message": " "},
    {"kind": "sms", "message": "\ud800"}, {"device_id": 1},
])
def test_invalid_drafts_do_not_queue(draft_devices, overrides):
    laptop, owner, phone, wifi, (addressed, _) = draft_devices
    path = "/api/phone-drafts"
    body = {"kind": "call", "device_id": addressed["device_id"], "number": "+12025550100", **overrides}
    assert laptop.post(path, headers=owner, json=body).status_code == 400
    assert phone.get(path, headers=bearer(addressed), **wifi).json == {"drafts": []}


def test_explicit_laptop_chat_commands_deliver_only_to_the_selected_phone(draft_devices, monkeypatch):
    laptop, owner, phone, wifi, (addressed, other) = draft_devices
    device_id = addressed["device_id"]

    def fail(*args, **kwargs):
        raise AssertionError("Draft command entered the model path")

    monkeypatch.setattr(core, "receive_chat_message", fail)
    monkeypatch.setattr(core, "chat_with_companion", fail)
    devices = laptop.post("/api/chat", headers=owner, json={"text": "/phone devices"})
    assert devices.status_code == 200 and devices.json["kind"] == "phone_draft_command"
    assert {row["id"] for row in devices.json["devices"]} == {device_id, other["device_id"]}
    call = laptop.post("/api/chat", headers=owner,
                       json={"text": f"/phone call {device_id} +1 (202) 555-0100"})
    text = "/phone sms " + device_id + " +12025550101\nTea\nচা\n"
    sms = laptop.post("/api/chat", headers=owner, json={"text": text, "sync": True})
    assert call.status_code == sms.status_code == 200
    assert "চা" not in str(sms.json)
    assert phone.post("/api/chat", headers=bearer(addressed), json={"text": text}, **wifi).status_code == 403
    assert phone.get("/api/phone-drafts", headers=bearer(other), **wifi).json == {"drafts": []}
    assert phone.get("/api/phone-drafts", headers=bearer(addressed), **wifi).json["drafts"] == [
        {**call.json["draft"], "kind": "call", "number": "+12025550100"},
        {**sms.json["draft"], "kind": "sms", "number": "+12025550101", "message": "Tea\nচা\n"},
    ]
    assert laptop.get("/api/chat/history", headers=owner).json == []


def test_draft_commands_reject_invalid_or_remote_inputs_without_forwarding(draft_devices, monkeypatch):
    laptop, owner, phone, wifi, (addressed, _) = draft_devices
    text = "/phone call " + addressed["device_id"] + " +12025550100"
    invalid_inputs = [
        "/phone call +12025550100",
        text + "\nExtra message",
        text.replace("/phone call", "/phone sms"),
        text.replace("+12025550100", "tel:+12025550100"),
    ]
    for invalid in invalid_inputs:
        response = laptop.post("/api/chat", headers=owner, json={"text": invalid})
        assert response.status_code == 400 and response.json["kind"] == "phone_draft_command"
    attachment = laptop.post("/api/chat", headers=owner,
                             data={"text": text, "image": (BytesIO(b"test"), "test.png")})
    assert attachment.status_code == 400
    assert phone.get("/api/phone-drafts", headers=bearer(addressed), **wifi).json == {"drafts": []}

    monkeypatch.setattr(app, "_is_client_mode", True)
    monkeypatch.setattr(app, "_client_mode_config", {"mode": "remote"})

    def fail(*args, **kwargs):
        raise AssertionError("A draft command was forwarded")

    monkeypatch.setattr(app, "_forward_chat_to_vps", fail)
    for sync in (True, False):
        assert laptop.post("/api/chat", headers=owner, json={"text": text, "sync": sync}).status_code == 400


def test_phone_command_mentions_still_use_normal_chat(draft_devices, monkeypatch):
    laptop, owner, _, _, _ = draft_devices
    monkeypatch.setattr(core, "receive_chat_message", lambda text, **kwargs: {"queued": text})
    text = "Can you explain /phone devices?"
    assert laptop.post("/api/chat", headers=owner, json={"text": text}).json == {"queued": text}
