from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from hashlib import sha256
import json
import sqlite3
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
    proposal = laptop.post(PATH, json=CHECKLIST, headers=owner).json
    approve = PATH + "/packing/1/approve"
    confirmation = {"digest": proposal["digest"], "confirm": True}
    assert laptop.post(approve, json=confirmation, headers=guest).status_code == 403
    assert laptop.post(approve, json=confirmation, headers=owner, **wifi).status_code == 403
    assert wifi_client.post(approve, json=confirmation, headers=phone, **wifi).status_code == 404
    assert laptop.get(PATH + "/packing/1", headers=owner).json["status"] == "pending"
    assert laptop.post(approve, json=confirmation, headers=owner).status_code == 200
    run = PATH + "/packing/1/run"
    run_body = {"digest": proposal["digest"], "text": "Example"}
    assert laptop.post(run, json=run_body, headers=guest).status_code == 403
    assert laptop.post(run, json=run_body, headers=owner, **wifi).status_code == 403
    assert wifi_client.post(run, json=run_body, headers=phone, **wifi).status_code == 404
    control = PATH + "/packing/control"
    disabled = {"mode": "disabled", "confirm": True, "revision": 0}
    assert laptop.put(control, json=disabled, headers=guest).status_code == 403
    assert laptop.put(control, json=disabled, headers=owner, **wifi).status_code == 403
    assert wifi_client.put(control, json=disabled, headers=phone, **wifi).status_code == 404
    preview = PATH + "/packing/1/preview"
    assert laptop.get(preview, headers=guest).status_code == 403
    assert wifi_client.get(preview, headers=phone, **wifi).status_code == 404


def test_preview_shows_the_exact_pending_version_without_approval_or_user_input(shared_backend, tmp_path):
    client = shared_backend.test_client()
    account = auth.get_or_create_local_single_device_user()
    owner = bearer(account)
    first = client.post(PATH, headers=owner, json={**CHECKLIST, "settings": {"heading": "First"}}).json
    second = client.post(PATH, headers=owner, json={**CHECKLIST, "settings": {"heading": "Second"}}).json
    response = client.get(PATH + "/packing/1/preview", headers=owner, query_string={"text": "Private input"})
    assert response.status_code == 200 and response.cache_control.no_store
    assert response.json == {
        "skill_id": "packing", "version": 1, "digest": first["digest"], "status": "pending",
        "capability": "text.checklist", "synthetic": True, "side_effects": [],
        "sample_text": "Pack a charger\nBring a notebook",
        "markdown": "## First\n\n- [ ] Pack a charger\n- [ ] Bring a notebook\n",
    }
    assert client.get(PATH + "/packing/2/preview", headers=owner).json["digest"] == second["digest"]
    assert client.get(PATH + "/packing/3/preview", headers=owner).status_code == 404
    assert client.get(PATH + "/packing/1", headers=owner).json == first
    assert client.post(PATH + "/packing/1/run", headers=owner,
                       json={"digest": first["digest"], "text": "Tea"}).status_code == 409
    db = tmp_path / "users" / account["user_id"] / "skill_proposals.sqlite3"
    with closing(sqlite3.connect(db)) as conn, conn:
        assert conn.execute("SELECT COUNT(*) FROM approvals").fetchone()[0] == 0
        conn.execute("UPDATE proposals SET payload = ? WHERE skill_id = ? AND version = 1", ("{}", "packing"))
    assert client.get(PATH + "/packing/1/preview", headers=owner).status_code == 409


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


def test_explicit_approval_matches_the_reviewed_version_and_digest(shared_backend):
    client = shared_backend.test_client()
    owner = bearer(auth.get_or_create_local_single_device_user())
    first = client.post(PATH, json=CHECKLIST, headers=owner).json
    second = client.post(PATH, json={**CHECKLIST, "name": "Updated checklist"}, headers=owner).json
    confirmation = {"digest": first["digest"], "confirm": True}
    approve_first = PATH + "/packing/1/approve"
    approve_second = PATH + "/packing/2/approve"
    for bad in ({"digest": first["digest"]}, {**confirmation, "confirm": 1},
                {**confirmation, "digest": "wrong"}, {**confirmation, "activate": True}):
        assert client.post(approve_first, json=bad, headers=owner).status_code == 400
    assert client.post(approve_second, json=confirmation, headers=owner).status_code == 409
    assert client.post(PATH + "/packing/3/approve", json=confirmation, headers=owner).status_code == 404
    response = client.post(approve_first, json=confirmation, headers=owner)
    assert response.status_code == 200
    approved = response.json
    assert approved == {**first, "status": "approved", "approved_at": approved["approved_at"]}
    assert approved["approved_at"]
    assert client.post(approve_first, json=confirmation, headers=owner).json == approved
    assert client.post(PATH, json=CHECKLIST, headers=owner).json == approved
    assert client.get(PATH + "/packing/2", headers=owner).json == second
    assert client.get(PATH, headers=owner).json["proposals"] == [second, approved]


def test_old_database_adds_approval_table_and_concurrent_confirmation_records_one_decision(tmp_path):
    path = tmp_path / "skill_proposals.sqlite3"
    proposal = skill_proposals.validate_proposal(CHECKLIST)
    payload = json.dumps(proposal, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    digest = sha256(payload.encode()).hexdigest()
    original = ("packing", 1, digest, payload, "2026-11-24T12:00:00+00:00")
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.execute("""CREATE TABLE proposals (
            skill_id TEXT NOT NULL, version INTEGER NOT NULL, digest TEXT NOT NULL,
            payload TEXT NOT NULL, created_at TEXT NOT NULL,
            PRIMARY KEY (skill_id, version), UNIQUE (skill_id, digest)
        )""")
        conn.execute("INSERT INTO proposals VALUES (?, ?, ?, ?, ?)", original)
    with ThreadPoolExecutor(max_workers=4) as pool:
        approvals = list(pool.map(lambda _: skill_proposals.approve_proposal(tmp_path, "packing", 1, digest), range(4)))
    assert all(item == approvals[0] for item in approvals)
    assert approvals[0]["status"] == "approved"
    with closing(sqlite3.connect(path)) as conn:
        assert conn.execute("SELECT * FROM proposals").fetchall() == [original]
        assert conn.execute("SELECT * FROM approvals").fetchall() == [
            ("packing", 1, digest, approvals[0]["approved_at"]),
        ]


def test_run_formats_only_the_exact_approved_payload_without_storing_input(shared_backend, tmp_path):
    client = shared_backend.test_client()
    account = auth.get_or_create_local_single_device_user()
    owner = bearer(account)
    proposal = {**CHECKLIST, "settings": {"heading": "Trip <list>"}}
    first = client.post(PATH, json=proposal, headers=owner).json
    second = client.post(PATH, json={**proposal, "name": "Updated checklist"}, headers=owner).json
    first_run = PATH + "/packing/1/run"
    second_run = PATH + "/packing/2/run"
    private_text = "Do not retain this line"
    run_body = {"digest": first["digest"], "text": f" Rice \r\n\r\nচা\n{private_text}\n<script>"}
    assert client.post(first_run, json=run_body, headers=owner).status_code == 409
    assert client.post(PATH + "/packing/1/approve",
                       json={"digest": first["digest"], "confirm": True}, headers=owner).status_code == 200
    assert client.post(second_run, json=run_body, headers=owner).status_code == 409
    assert client.post(second_run, json={**run_body, "digest": second["digest"]}, headers=owner).status_code == 409
    result = client.post(first_run, json=run_body, headers=owner)
    assert result.status_code == 200 and result.cache_control.no_store
    assert result.json == {
        "skill_id": "packing", "version": 1, "digest": first["digest"],
        "markdown": f"## Trip \\<list\\>\n\n- [ ] Rice\n- [ ] চা\n- [ ] {private_text}\n- [ ] \\<script\\>\n",
    }
    for text in (" ", "x" * 4097, "x\n" * 41, "x\0", "\ud800"):
        assert client.post(first_run, json={**run_body, "text": text}, headers=owner).status_code == 400
    unicode_limit = "🙂" * 4096
    assert client.post(first_run, json={**run_body, "text": unicode_limit}, headers=owner).status_code == 200
    assert client.get("/api/chat/history", headers=owner).json == []
    db = tmp_path / "users" / account["user_id"] / "skill_proposals.sqlite3"
    assert private_text.encode() not in db.read_bytes()

    with closing(sqlite3.connect(db)) as conn, conn:
        conn.execute("UPDATE proposals SET payload = ? WHERE skill_id = ? AND version = 1", ("{}", "packing"))
    assert client.post(first_run, json=run_body, headers=owner).status_code == 409


def test_disabling_and_restoring_only_an_approved_version(shared_backend, tmp_path):
    client = shared_backend.test_client()
    account = auth.get_or_create_local_single_device_user()
    owner = bearer(account)
    for heading in ("First", "Second", "Third"):
        proposal = client.post(PATH, headers=owner, json={**CHECKLIST, "settings": {"heading": heading}}).json
        if heading == "Third":
            third = proposal
            continue
        approved = client.post(f"{PATH}/packing/{proposal['version']}/approve", headers=owner,
                               json={"digest": proposal["digest"], "confirm": True}).json
        if heading == "First":
            first = approved
        else:
            second = approved
    control = PATH + "/packing/control"

    def run(proposal):
        return client.post(f"{PATH}/packing/{proposal['version']}/run", headers=owner,
                           json={"digest": proposal["digest"], "text": "Tea"})

    assert client.get(control, headers=owner).json == {"skill_id": "packing", "mode": "approved_versions", "revision": 0}
    assert run(first).status_code == run(second).status_code == 200
    assert client.put(control, headers=owner, json={"confirm": True, "revision": 0}).status_code == 400
    disabled_request = {"mode": "disabled", "confirm": True, "revision": 0}
    disabled = client.put(control, headers=owner, json=disabled_request).json
    assert disabled["mode"] == "disabled"
    assert client.put(control, headers=owner, json=disabled_request).json == disabled
    assert run(first).status_code == run(second).status_code == 409

    restore = {"mode": "selected", "confirm": True, "revision": disabled["revision"],
               "version": 1, "digest": first["digest"]}
    assert client.put(control, headers=owner, json={**restore, "digest": second["digest"]}).status_code == 409
    assert client.put(control, headers=owner,
                      json={**restore, "version": 3, "digest": third["digest"]}).status_code == 409
    restored_response = client.put(control, headers=owner, json=restore)
    assert restored_response.status_code == 200
    restored = restored_response.json
    assert restored["mode"] == "selected" and restored["revision"] > disabled["revision"]
    assert client.put(control, headers=owner, json=restore).json == restored
    assert client.put(control, headers=owner, json=disabled_request).status_code == 409
    assert run(first).json["markdown"].startswith("## First")
    assert run(second).status_code == 409
    assert client.get(PATH + "/packing/2", headers=owner).json == second
    db = tmp_path / "users" / account["user_id"] / "skill_proposals.sqlite3"
    with closing(sqlite3.connect(db)) as conn:
        assert conn.execute("SELECT version FROM skill_control_events ORDER BY revision").fetchall() == [(None,), (1,)]
