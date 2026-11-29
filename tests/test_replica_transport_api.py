from uuid import uuid4

import pytest
from werkzeug.test import Client
from werkzeug.wrappers import Response

import auth
from scripts.serve_private_pairing import wifi_app
from test_shared_memory_backend import bearer, shared_backend, sign_in  # noqa: F401

PREFIX = "/api/replica-transport"
SECURE = {"base_url": "https://192.168.1.2", "environ_overrides": {"REMOTE_ADDR": "192.168.1.3"}}


@pytest.fixture
def transport(shared_backend, monkeypatch):
    monkeypatch.setenv("SORA_LOCAL_PAIRING", "1")
    owner = shared_backend.test_client()
    account = auth.get_or_create_local_single_device_user()
    phone = sign_in(owner, auth.generate_invitation_codes(1)[0])
    owner_id = owner.get("/api/memory-sync/identity", headers=bearer(account)).json["replica_id"]
    phone_id = owner.get("/api/memory-sync/identity", headers=bearer(phone)).json["replica_id"]
    owner.post("/api/memory-sync/peers", headers=bearer(phone), json={"replica_id": owner_id})
    code = owner.post("/api/pairing/code", headers=bearer(account)).json["code"]
    wifi = Client(wifi_app(shared_backend), Response)
    paired = wifi.post("/api/pairing/redeem", json={"code": code}, **SECURE).json
    return owner, wifi, account, phone, owner_id, phone_id, paired


def bind(values, datasets=None):
    owner, wifi, account, phone, owner_id, phone_id, paired = values
    return owner.put("/api/pairing/devices/" + paired["device_id"] + "/replica",
                     headers=bearer(account), json={"replica_id": phone_id, "datasets": datasets or ["core", "notes", "archive", "journals"]})


def test_existing_pairing_needs_explicit_replica_binding(transport):
    owner, wifi, account, phone, a, b, paired = transport
    data = {"replica_id": b}
    assert wifi.post(PREFIX + "/status", headers=bearer(paired), json=data, **SECURE).status_code == 403
    response = bind(transport)
    assert response.status_code == 200
    assert bind(transport).json == response.json
    status = wifi.post(PREFIX + "/status", headers=bearer(paired), json=data, **SECURE)
    assert status.status_code == 200
    assert status.json == {"protocol": 1, "replica_id": a, "bound_replica_id": b, "datasets": ["core", "notes", "archive", "journals"]}
    assert "no-store" in status.headers["Cache-Control"]
    assert wifi.post(PREFIX + "/status", headers=bearer(paired), json={"replica_id": str(uuid4())}, **SECURE).status_code == 403


def test_bound_phone_uploads_and_downloads_without_owner_management_access(transport):
    owner, wifi, account, phone, a, b, paired = transport
    assert bind(transport).status_code == 200
    assert owner.patch("/api/core-memory/human", headers=bearer(phone), json={"content": "Offline phone fact", "expected_revision": 0}).status_code == 200
    bundle = owner.post("/api/memory-sync/export", headers=bearer(phone), json={}).json
    assert wifi.post(PREFIX + "/core/push", headers=bearer(paired), json={"replica_id": b, "bundle": bundle}, **SECURE).status_code == 200
    assert owner.get("/api/core-memory", headers=bearer(account)).json["blocks"]["human"]["content"] == "Offline phone fact"
    page = wifi.post(PREFIX + "/core/pull", headers=bearer(paired), json={"replica_id": b}, **SECURE)
    assert page.status_code == 200 and page.json["bundle"]["replica_id"] == a
    assert owner.post("/api/memory-sync/import", headers=bearer(phone), json=page.json["bundle"]).status_code == 200
    for path in ("/api/pairing/devices", "/api/memory-sync/identity", "/api/owner/ai-config"):
        assert wifi.get(path, headers=bearer(paired), **SECURE).status_code == 404
    assert wifi.post(PREFIX + "/status", headers=bearer(account), json={"replica_id": b}, **SECURE).status_code == 401


def test_dataset_scope_and_source_identity_are_enforced(transport):
    owner, wifi, account, phone, a, b, paired = transport
    assert bind(transport, ["notes"]).status_code == 200
    for action in ("pull", "push"):
        assert wifi.post(PREFIX + "/core/" + action, headers=bearer(paired), json={"replica_id": b}, **SECURE).status_code == 403
    assert wifi.post(PREFIX + "/notes/pull", headers=bearer(paired), json={"replica_id": b}, **SECURE).status_code == 200
    packet = {"protocol": 1, "scope": "personal-notes", "replica_id": str(uuid4()), "records": []}
    assert wifi.post(PREFIX + "/notes/push", headers=bearer(paired), json={"replica_id": b, "bundle": packet}, **SECURE).status_code == 403


def test_unbind_revoke_and_peer_untrust_stop_subsequent_transfer(transport):
    owner, wifi, account, phone, a, b, paired = transport
    route = "/api/pairing/devices/" + paired["device_id"]
    assert bind(transport).status_code == 200
    assert owner.delete(route + "/replica", headers=bearer(account)).status_code == 204
    assert wifi.post(PREFIX + "/status", headers=bearer(paired), json={"replica_id": b}, **SECURE).status_code == 403
    assert bind(transport).status_code == 200
    assert owner.delete("/api/memory-sync/peers/" + b, headers=bearer(account)).status_code == 204
    assert wifi.post(PREFIX + "/status", headers=bearer(paired), json={"replica_id": b}, **SECURE).status_code == 403
    assert bind(transport).status_code == 200
    assert owner.delete(route, headers=bearer(account)).status_code == 204
    assert wifi.post(PREFIX + "/status", headers=bearer(paired), json={"replica_id": b}, **SECURE).status_code == 401


def test_binding_identities_cannot_silently_change(transport):
    owner, wifi, account, phone, a, b, paired = transport
    assert bind(transport).status_code == 200
    route = "/api/pairing/devices/" + paired["device_id"] + "/replica"
    assert owner.put(route, headers=bearer(account), json={"replica_id": str(uuid4()), "datasets": ["core"]}).status_code == 409
    import storage
    from pathlib import Path
    with owner.application.test_request_context("/api/core-memory", headers=bearer(account)):
        assert auth.check_request() is None
        (Path(storage.get_data_dir()) / "memory_replica.sqlite3").unlink()
    assert wifi.post(PREFIX + "/status", headers=bearer(paired), json={"replica_id": b}, **SECURE).status_code == 403


@pytest.mark.parametrize("payload", [[], {}, {"replica_id": "bad", "datasets": ["notes"]},
    {"replica_id": str(uuid4()), "datasets": []}, {"replica_id": str(uuid4()), "datasets": ["notes", "notes"]}])
def test_invalid_binding_does_not_enable_transport(transport, payload):
    owner, wifi, account, phone, a, b, paired = transport
    response = owner.put("/api/pairing/devices/" + paired["device_id"] + "/replica", headers=bearer(account), json=payload)
    assert response.status_code == 400
    assert wifi.post(PREFIX + "/status", headers=bearer(paired), json={"replica_id": b}, **SECURE).status_code == 403


def test_private_listener_requires_tls_bearer_json_and_correct_device(transport):
    owner, wifi, account, phone, a, b, paired = transport
    assert bind(transport).status_code == 200
    assert wifi.post(PREFIX + "/status", headers=bearer(paired), json={"replica_id": b}).status_code == 404
    assert wifi.post(PREFIX + "/status", query_string={"token": paired["token"]}, json={"replica_id": b}, **SECURE).status_code == 401
    assert wifi.post(PREFIX + "/status", headers=bearer(paired), data="not json", **SECURE).status_code == 404
    code = owner.post("/api/pairing/code", headers=bearer(account)).json["code"]
    other = wifi.post("/api/pairing/redeem", json={"code": code}, **SECURE).json
    assert wifi.post(PREFIX + "/status", headers=bearer(other), json={"replica_id": b}, **SECURE).status_code == 403
