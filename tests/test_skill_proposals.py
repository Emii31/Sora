from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import stat

import pytest
from werkzeug.test import Client
from werkzeug.wrappers import Response

import auth
from scripts.serve_private_pairing import wifi_app
import skill_proposals
from test_shared_memory_backend import bearer, shared_backend, sign_in  # noqa: F401
from tools import get_registry


PATH = "/api/skill-proposals"
CHECKLIST = {
    "schema_version": 1,
    "skill_id": "packing",
    "name": "Packing checklist",
    "description": "Format text supplied by the owner.",
    "capability": "text.checklist",
    "settings": {},
}


def test_owner_submission_creates_immutable_versions_and_does_not_register_tools(shared_backend, tmp_path):
    client = shared_backend.test_client()
    account = auth.get_or_create_local_single_device_user()
    headers = bearer(account)
    tools_before = set(get_registry().get_handlers())
    response = client.post(PATH, json=CHECKLIST, headers=headers)
    assert response.status_code == 201 and response.cache_control.no_store
    first = response.json
    canonical = {**CHECKLIST, "settings": {"heading": ""}}
    serialized = json.dumps(canonical, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    assert first == {
        **canonical, "version": 1, "digest": sha256(serialized.encode()).hexdigest(),
        "created_at": first["created_at"], "status": "pending",
    }
    repeat = client.post(PATH, json=canonical, headers=headers)
    assert repeat.status_code == 200 and repeat.json == first
    amended = {**CHECKLIST, "settings": {"heading": "Pack for the trip"}}
    response = client.post(PATH, json=amended, headers=headers)
    assert response.status_code == 201 and response.json["version"] == 2
    assert response.json["digest"] != first["digest"] and response.json["status"] == "pending"
    assert client.get(PATH + "/packing/1", headers=headers).json == first
    listing = client.get(PATH, headers=headers).json
    assert [proposal["version"] for proposal in listing["proposals"]] == [2, 1]
    assert client.get(PATH + "/packing/9223372036854775808", headers=headers).status_code == 404
    assert set(get_registry().get_handlers()) == tools_before
    database = tmp_path / "users" / account["user_id"] / "skill_proposals.sqlite3"
    assert stat.S_IMODE(database.stat().st_mode) == 0o600


def test_only_the_local_owner_with_a_bearer_can_access_proposals(shared_backend, monkeypatch):
    monkeypatch.setenv("SORA_LOCAL_PAIRING", "1")
    laptop = shared_backend.test_client()
    account = auth.get_or_create_local_single_device_user()
    owner = bearer(account)
    invite, = auth.generate_invitation_codes(1, ip="192.0.2.10")
    guest = bearer(sign_in(laptop, invite))
    wifi_client = Client(wifi_app(shared_backend), Response)
    wifi = {"base_url": "https://192.168.1.2", "environ_overrides": {"REMOTE_ADDR": "192.168.1.3"}}
    code = laptop.post("/api/pairing/code", headers=owner).json["code"]
    phone = bearer(wifi_client.post("/api/pairing/redeem", json={"code": code}, **wifi).json)

    assert laptop.get(PATH).status_code == 401
    assert laptop.get(PATH, query_string={"token": account["token"]}).status_code == 403
    assert laptop.get(PATH, headers=guest).status_code == 403
    assert laptop.post(PATH, json=CHECKLIST, headers=guest).status_code == 403
    assert laptop.post(PATH, json=CHECKLIST, headers=owner, **wifi).status_code == 403
    assert wifi_client.get(PATH, headers=phone, **wifi).status_code == 404
    assert wifi_client.post(PATH, json=CHECKLIST, headers=phone, **wifi).status_code == 404
    assert laptop.get(PATH, headers=owner).json == {"proposals": [], "next_offset": None}


@pytest.mark.parametrize("changes", [
    {"schema_version": True}, {"schema_version": 2}, {"skill_id": "../../tools"},
    {"name": "x" * 81}, {"description": "line\nbreak"}, {"capability": "shell"},
    {"settings": {"command": "pwd"}}, {"settings": {"heading": "\ud800"}}, {"status": "approved"},
])
def test_rejects_unsupported_or_out_of_bounds_proposals(shared_backend, changes):
    client = shared_backend.test_client()
    headers = bearer(auth.get_or_create_local_single_device_user())
    assert client.post(PATH, json={**CHECKLIST, **changes}, headers=headers).status_code == 400
    assert client.get(PATH, headers=headers).json["proposals"] == []


def test_retry_is_atomic_and_store_isolation_follows_the_account_directory(tmp_path):
    owner_dir = tmp_path / "owner"
    other_dir = tmp_path / "other"
    owner_dir.mkdir()
    other_dir.mkdir()
    with ThreadPoolExecutor(max_workers=4) as pool:
        outcomes = list(pool.map(lambda _: skill_proposals.submit_proposal(owner_dir, CHECKLIST), range(4)))
    assert sum(created for _, created in outcomes) == 1
    first = outcomes[0][0]
    assert all(result == first for result, _ in outcomes)
    assert skill_proposals.read_proposal(owner_dir, "packing", 1) == first
    assert skill_proposals.read_proposal(other_dir, "packing", 1) is None
    assert skill_proposals.list_proposals(other_dir, 0)["proposals"] == []
