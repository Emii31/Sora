import json

import pytest

import auth
from test_shared_memory_backend import bearer, shared_backend, sign_in  # noqa: F401

BASE = "/api/memory-sync"


def accounts(client):
    return [sign_in(client, code) for code in auth.generate_invitation_codes(2)]


def sync(client, account, route, payload):
    response = client.post(BASE + route, headers=bearer(account), json=payload)
    assert response.status_code == 200, response.get_data(as_text=True)
    return response.json


def edit(client, account, text):
    headers = bearer(account)
    revision = client.get("/api/core-memory", headers=headers).json["blocks"]["human"]["revision"]
    response = client.patch("/api/core-memory/human", headers=headers,
                            json={"content": text, "expected_revision": revision})
    assert response.status_code == 200


def test_separate_accounts_exchange_core_memory_without_credentials(shared_backend, tmp_path):
    client = shared_backend.test_client()
    phone, laptop = accounts(client)
    identities = [client.get(BASE + "/identity", headers=bearer(account)).json for account in (phone, laptop)]
    assert identities[0]["replica_id"] != identities[1]["replica_id"]
    edit(client, phone, "I prefer green and local services.")
    packet = sync(client, phone, "/export", {})
    encoded = json.dumps(packet)
    for account in (phone, laptop):
        assert account["token"] not in encoded
        assert account["user_id"] not in encoded
    assert client.post(BASE + "/import", headers=bearer(laptop), json=packet).status_code == 403
    for owner, other in ((phone, identities[1]), (laptop, identities[0])):
        sync(client, owner, "/peers", {"replica_id": other["replica_id"]})
    assert sync(client, laptop, "/import", packet)["conflicts"] == 0
    assert client.get("/api/core-memory", headers=bearer(laptop)).json["blocks"]["human"]["content"] == "I prefer green and local services."
    # Files remain independently account-scoped; no account manifest is copied.
    for account in (phone, laptop):
        directory = tmp_path / "users" / account["user_id"]
        assert json.loads((directory / "account_manifest.json").read_text())["user_id"] == account["user_id"]
        assert (directory / "memory_replica.sqlite3").stat().st_mode & 0o777 == 0o600
    sync(client, phone, "/import", sync(client, laptop, "/export", {}))
    edit(client, phone, "Phone correction")
    edit(client, laptop, "Laptop correction")
    assert sync(client, laptop, "/import", sync(client, phone, "/export", {}))["conflicts"] == 1
    conflicts = client.get(BASE + "/conflicts", headers=bearer(laptop))
    assert "no-store" in conflicts.headers["Cache-Control"]
    [conflict] = conflicts.json["conflicts"]
    sync(client, laptop, "/resolve", {"id": conflict["id"], "expected_version": conflict["expected_version"], "choice": "incoming"})
    sync(client, phone, "/import", sync(client, laptop, "/export", {}))
    stale = sync(client, phone, "/export", {})
    edit(client, phone, "")
    sync(client, laptop, "/import", sync(client, phone, "/export", {}))
    sync(client, laptop, "/import", stale)
    assert client.get("/api/core-memory", headers=bearer(laptop)).json["blocks"]["human"]["content"] == ""


def test_sync_requires_bearer_and_local_management(shared_backend):
    client = shared_backend.test_client()
    account = auth.get_or_create_local_single_device_user()
    url = BASE + "/identity"
    assert client.get(url).status_code == 401
    assert client.get(url, query_string={"token": account["token"]}).status_code == 401
    assert client.get(url, headers=bearer(account), base_url="https://sora.test",
                      environ_overrides={"REMOTE_ADDR": "192.0.2.20"}).status_code == 403
    assert client.get(url, headers=bearer(account), base_url="http://untrusted.example").status_code == 403
    assert client.get(url, headers=bearer(account)).status_code == 200


@pytest.mark.parametrize(("payload", "content_type", "status"), [
    ("[]", "application/json", 400),
    ("not json", "application/json", 400),
    ("{}", "text/plain", 415),
    ("x" * (128 * 1024 + 1), "application/json", 413),
    (json.dumps({"id": [], "expected_version": "x", "choice": []}), "application/json", 400),
])
def test_malformed_sync_requests_do_not_modify_memory(shared_backend, payload, content_type, status):
    client = shared_backend.test_client()
    account = auth.get_or_create_local_single_device_user()
    edit(client, account, "Keep this fact")
    response = client.post(BASE + "/resolve", headers=bearer(account), data=payload, content_type=content_type)
    assert response.status_code == status
    assert client.get("/api/core-memory", headers=bearer(account)).json["blocks"]["human"]["content"] == "Keep this fact"


def test_revoked_replica_rejected_and_identity_is_stable(shared_backend):
    client = shared_backend.test_client()
    phone, laptop = accounts(client)
    peer = client.get(BASE + "/identity", headers=bearer(phone)).json["replica_id"]
    sync(client, laptop, "/peers", {"replica_id": peer})
    assert client.get(BASE + "/identity", headers=bearer(phone)).json["replica_id"] == peer
    assert client.delete(BASE + "/peers/" + peer, headers=bearer(laptop)).status_code == 204
    packet = sync(client, phone, "/export", {})
    assert client.post(BASE + "/import", headers=bearer(laptop), json=packet).status_code == 403


def test_existing_phone_pairing_does_not_implicitly_grant_replica_management(shared_backend, monkeypatch):
    monkeypatch.setenv("SORA_LOCAL_PAIRING", "1")
    client = shared_backend.test_client()
    owner = auth.get_or_create_local_single_device_user()
    grant = client.post("/api/pairing/code", headers=bearer(owner)).json
    paired = client.post("/api/pairing/redeem", json={"code": grant["code"]}, base_url="https://sora.test").json
    for method, route, data in (("get", "/identity", None), ("post", "/import", {}), ("post", "/peers", {})):
        response = getattr(client, method)(BASE + route, headers=bearer(paired),
                                           json=data, base_url="https://sora.test")
        assert response.status_code == 403
