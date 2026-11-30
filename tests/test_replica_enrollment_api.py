from concurrent.futures import ThreadPoolExecutor
from uuid import uuid4

import pytest
from werkzeug.test import Client
from werkzeug.wrappers import Response

import auth
import device_pairing
from scripts.serve_private_pairing import wifi_app
from test_shared_memory_backend import bearer, shared_backend, sign_in  # noqa: F401

SECURE = {"base_url": "https://192.168.1.2", "environ_overrides": {"REMOTE_ADDR": "192.168.1.3"}}


def setup(app, monkeypatch):
    monkeypatch.setenv("SORA_LOCAL_PAIRING", "1")
    owner = app.test_client()
    account = auth.get_or_create_local_single_device_user()
    peer = sign_in(owner, auth.generate_invitation_codes(1)[0])
    peer_id = owner.get("/api/memory-sync/identity", headers=bearer(peer)).json["replica_id"]
    result = owner.post("/api/pairing/replica-code", headers=bearer(account),
                        json={"replica_id": peer_id, "datasets": ["core", "notes"]})
    assert result.status_code == 201
    return owner, Client(wifi_app(app), Response), account, peer_id, result.json


def test_invitation_redeems_pair_and_replica_grant_once(shared_backend, monkeypatch, tmp_path):
    owner, wifi, account, peer, invite = setup(shared_backend, monkeypatch)
    assert wifi.post("/api/pairing/redeem", json={"code": invite["code"]}, **SECURE).status_code == 401
    payload = {"code": invite["code"], "name": "Independent phone", "replica_id": peer}
    redeemed = wifi.post("/api/pairing/replica-redeem", json=payload, **SECURE)
    assert redeemed.status_code == 201
    assert "no-store" in redeemed.headers["Cache-Control"]
    assert redeemed.json["owner_replica_id"] == invite["owner_replica_id"]
    assert wifi.post("/api/pairing/replica-redeem", json=payload, **SECURE).status_code == 401
    status = wifi.post("/api/replica-transport/status", headers=bearer(redeemed.json), json={"replica_id": peer}, **SECURE)
    assert status.status_code == 200 and status.json["datasets"] == ["core", "notes"]
    for route in ("/api/chat/history", "/api/core-memory", "/api/notes"):
        assert wifi.get(route, headers=bearer(redeemed.json), **SECURE).status_code == 403
    database = (tmp_path / "_admin" / "local_pairing.sqlite3").read_bytes()
    assert invite["code"].encode() not in database
    assert redeemed.json["token"].encode() not in database


def test_wrong_peer_or_revoked_approval_does_not_consume_invitation(shared_backend, monkeypatch):
    owner, wifi, account, peer, invite = setup(shared_backend, monkeypatch)
    payload = {"code": invite["code"], "name": "Phone", "replica_id": str(uuid4())}
    assert wifi.post("/api/pairing/replica-redeem", json=payload, **SECURE).status_code == 401
    assert owner.delete("/api/memory-sync/peers/" + peer, headers=bearer(account)).status_code == 204
    payload["replica_id"] = peer
    assert wifi.post("/api/pairing/replica-redeem", json=payload, **SECURE).status_code == 401
    owner.post("/api/memory-sync/peers", headers=bearer(account), json={"replica_id": peer})
    assert wifi.post("/api/pairing/replica-redeem", json=payload, **SECURE).status_code == 201


def test_replica_invitation_requires_private_tls_and_owner_issue(shared_backend, monkeypatch):
    owner, wifi, account, peer, invite = setup(shared_backend, monkeypatch)
    payload = {"code": invite["code"], "name": "Phone", "replica_id": peer}
    assert wifi.post("/api/pairing/replica-redeem", json=payload).status_code == 404
    assert wifi.post("/api/pairing/replica-code", headers=bearer(account), json={}, **SECURE).status_code == 404
    assert owner.post("/api/pairing/replica-code", json={"replica_id": peer, "datasets": ["notes"]}).status_code == 401
    bad = dict(payload, user_id=account["user_id"])
    assert wifi.post("/api/pairing/replica-redeem", json=bad, **SECURE).status_code == 400


def test_expiry_and_concurrent_redemption_are_atomic(tmp_path, monkeypatch):
    now = 1000
    monkeypatch.setattr(device_pairing.time, "time", lambda: now)
    peer, owner = str(uuid4()), str(uuid4())
    expired = device_pairing.issue_replica_code(tmp_path, "user", peer, owner, ["notes"])
    now = expired["expires_at"]
    assert device_pairing.redeem_replica_code(tmp_path, expired["code"], "Phone", peer, lambda *args: True) is None
    invite = device_pairing.issue_replica_code(tmp_path, "user", peer, owner, ["notes"])
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda _: device_pairing.redeem_replica_code(
            tmp_path, invite["code"], "Phone", peer, lambda *args: True), range(8)))
    [result] = [value for value in results if value]
    assert device_pairing.replica_grant(tmp_path, "user", result["device_id"])["replica_id"] == peer


def test_legacy_invitation_cannot_be_upgraded_without_owner_scope(tmp_path):
    code, _ = device_pairing.issue_code(tmp_path, "user")
    assert device_pairing.redeem_replica_code(tmp_path, code, "Phone", str(uuid4()), lambda *args: True) is None
    assert device_pairing.redeem_code(tmp_path, code, "Phone", lambda *args: True)


def test_owner_replica_reset_invalidates_old_invitation(shared_backend, monkeypatch, tmp_path):
    owner, wifi, account, peer, invite = setup(shared_backend, monkeypatch)
    (tmp_path / "users" / account["user_id"] / "memory_replica.sqlite3").unlink()
    owner.post("/api/memory-sync/peers", headers=bearer(account), json={"replica_id": peer})
    payload = {"code": invite["code"], "name": "Phone", "replica_id": peer}
    assert wifi.post("/api/pairing/replica-redeem", json=payload, **SECURE).status_code == 401
    assert owner.get("/api/pairing/devices", headers=bearer(account)).json["devices"] == []


def test_new_invitation_replaces_old_secret(shared_backend, monkeypatch):
    owner, wifi, account, peer, invite = setup(shared_backend, monkeypatch)
    newer = owner.post("/api/pairing/replica-code", headers=bearer(account),
                       json={"replica_id": peer, "datasets": ["notes"]}).json
    payload = {"code": invite["code"], "name": "Phone", "replica_id": peer}
    assert wifi.post("/api/pairing/replica-redeem", json=payload, **SECURE).status_code == 401
    payload["code"] = newer["code"]
    redeemed = wifi.post("/api/pairing/replica-redeem", json=payload, **SECURE)
    assert redeemed.status_code == 201 and redeemed.json["datasets"] == ["notes"]
