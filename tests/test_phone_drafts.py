import pytest
from werkzeug.test import Client
from werkzeug.wrappers import Response

import auth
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
