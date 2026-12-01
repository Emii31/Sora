from contextlib import closing
import sqlite3

import pytest
from flask import g

import auth
from test_shared_memory_backend import shared_backend  # noqa: F401
from tools import ToolRegistry
from tools.inspect_skills import InspectSkillsTool
from tools.propose_skill import ProposeSkillTool

ARGS = {"skill_id": "packing-note", "name": "Packing", "description": "Save a packing checklist",
        "capability": "notes.checklist", "settings": {"title": "Packing"}}


def context_owner():
    account = auth.get_or_create_local_single_device_user()
    g.user_id = account["user_id"]
    g.user_data_dir = auth.get_user_data_dir(account["user_id"])
    g.skill_owner_authorized = True  # Represents server-verified background turn metadata.
    return g.user_data_dir


def test_real_registry_discovers_bounded_tools_and_proposal_has_no_approval_or_note_effect(shared_backend):
    registry = ToolRegistry.auto_discover()
    assert registry.get("inspect_skills") and registry.get("propose_skill")
    with shared_backend.app_context():
        directory = context_owner()
        result = registry.get("propose_skill").execute(ARGS)
        assert result["status"] == "ok" and result["proposal"]["status"] == "pending"
        assert result["approval_changed"] is False and result["execution_performed"] is False
        inspected = registry.get("inspect_skills").execute({"skill_id": "packing-note", "version": 1})
        assert inspected["proposal"]["digest"] == result["proposal"]["digest"]
        repeated = registry.get("propose_skill").execute(ARGS)
        assert repeated["created"] is False and repeated["proposal"]["version"] == 1
        from pathlib import Path
        assert not (Path(directory) / "personal_notes.sqlite3").exists()
        with closing(sqlite3.connect(Path(directory) / "skill_proposals.sqlite3")) as conn:
            assert conn.execute("SELECT COUNT(*) FROM approvals").fetchone()[0] == 0


def test_tools_work_in_background_app_context_without_request_and_fail_without_account(shared_backend):
    assert ProposeSkillTool().execute(ARGS)["status"] == "error"
    with shared_backend.app_context():
        assert InspectSkillsTool().execute({})["status"] == "error"
        context_owner()
        g.skill_owner_authorized = False
        assert InspectSkillsTool().execute({})["status"] == "error"
        g.skill_owner_authorized = True
        assert InspectSkillsTool().execute({})["supported_capabilities"] == ["text.checklist", "notes.checklist"]
        g.user_id = "_admin"
        assert ProposeSkillTool().execute(ARGS)["status"] == "error"


@pytest.mark.parametrize("change", [{"confirm": True}, {"status": "approved"},
    {"capability": "shell"}, {"settings": {"title": "Packing", "code": "something"}}])
def test_agent_cannot_change_approval_or_import_arbitrary_capabilities(shared_backend, change):
    with shared_backend.app_context():
        context_owner()
        assert ProposeSkillTool().execute({**ARGS, **change})["status"] == "error"
        assert InspectSkillsTool().execute({})["proposals"] == []


def test_duplicate_approved_or_disabled_proposal_never_changes_owner_decision(shared_backend):
    import skill_proposals
    with shared_backend.app_context():
        directory = context_owner()
        proposal = ProposeSkillTool().execute(ARGS)["proposal"]
        skill_proposals.approve_proposal(directory, "packing-note", 1, proposal["digest"])
        skill_proposals.set_skill_control(directory, "packing-note", 0, None)
        result = ProposeSkillTool().execute(ARGS)
        assert result["created"] is False and result["proposal"]["status"] == "approved"
        assert result["control"]["mode"] == "disabled" and result["approval_changed"] is False
        changed = ProposeSkillTool().execute({**ARGS, "settings": {"title": "New title"}})
        assert changed["proposal"]["version"] == 2 and changed["proposal"]["status"] == "pending"


@pytest.mark.parametrize("args", [{"offset": True}, {"version": 1}, {"skill_id": "../x", "version": 1},
                                  {"skill_id": "packing", "version": True}])
def test_malformed_lookups_fail_without_execution(shared_backend, args):
    with shared_backend.app_context():
        context_owner()
        assert InspectSkillsTool().execute(args)["status"] == "error"


def test_transport_authority_does_not_follow_the_account_identity_alone(shared_backend):
    import skill_agent
    account = auth.get_or_create_local_single_device_user()
    cases = [("Bearer " + account["token"], "127.0.0.1", True),
             ("Bearer sora-phone-invalid", "127.0.0.1", False),
             ("", "127.0.0.1", False), ("Bearer " + account["token"], "192.168.1.3", False)]
    for header, address, allowed in cases:
        with shared_backend.test_request_context("/api/chat", headers={"Authorization": header},
                                                environ_overrides={"REMOTE_ADDR": address}):
            context_owner()
            assert skill_agent.request_is_owner() is allowed
            assert (InspectSkillsTool().execute({})["status"] == "ok") is allowed


def test_mixed_or_unverified_batches_fail_closed_and_do_not_leave_sticky_authority(shared_backend):
    import core
    import skill_agent
    with shared_backend.app_context():
        directory = context_owner()
        identity = g.user_id
        owner = {"_user_id": identity, "_skill_owner_authorized": True}
        skill_agent.set_background_authority([owner], identity)
        assert InspectSkillsTool().execute({})["status"] == "ok"
        skill_agent.set_background_authority([owner, {"_user_id": identity}], identity)
        assert InspectSkillsTool().execute({})["status"] == "error"
        skill_agent.set_background_authority([owner], identity)
        core._csm_set_thread_context(identity, directory)
        assert InspectSkillsTool().execute({})["status"] == "error"


def test_chat_capture_uses_server_auth_and_keeps_authority_out_of_saved_messages(shared_backend, monkeypatch):
    import copy
    from unittest.mock import Mock
    import attention_engine
    import core
    import sleep_agent
    import storage
    account = auth.get_or_create_local_single_device_user()
    saved = []
    monkeypatch.setattr(storage, "append_chat_message", lambda row: saved.append(copy.deepcopy(row)))
    monkeypatch.setattr(core, "_record_proactive_response_if_any", lambda *_: None)
    monkeypatch.setattr(core, "_csm_start_quiet_timer", lambda *_: None)
    monkeypatch.setattr(core, "_csm_pending", {})
    monkeypatch.setattr(core, "_csm_state", {})
    monkeypatch.setattr(attention_engine, "get_attention_engine", lambda: Mock())
    monkeypatch.setattr(sleep_agent, "get_sleep_agent", lambda: Mock())
    for header, expected in [("Bearer " + account["token"], True), ("Bearer sora-phone-invalid", False)]:
        with shared_backend.test_request_context("/api/chat", headers={"Authorization": header},
                                                environ_overrides={"REMOTE_ADDR": "127.0.0.1"}):
            context_owner()
            core.receive_chat_message("Propose a packing helper")
            assert core._csm_pending[account["user_id"]][-1]["_skill_owner_authorized"] is expected
            assert "_skill_owner_authorized" not in saved[-1]
