"""Bounded agent discovery/proposals; approvals and execution remain owner actions."""
import re
import sqlite3

from flask import g, has_app_context, has_request_context, request

import auth
import skill_proposals
import storage
from device_pairing import direct_loopback


def request_is_owner():
    """Capture authority from transport/authentication, never message content."""
    if not has_request_context() or not direct_loopback(request):
        return False
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer "):
        return False
    identity, user = auth.get_user_by_token(header[7:].strip())
    return bool(user and identity == getattr(g, "user_id", None)
                and user.get("status") == "active"
                and user.get("account_type") == auth.LOCAL_SINGLE_DEVICE_ACCOUNT_TYPE)


def set_background_authority(batch, identity):
    if has_app_context():
        g.skill_owner_authorized = bool(batch) and all(
            isinstance(message, dict) and message.get("_user_id") == identity
            and message.get("_skill_owner_authorized") is True for message in batch)


def owner_directory():
    if not has_app_context() or not getattr(g, "user_id", None) or not getattr(g, "user_data_dir", None):
        raise ValueError("Use the local owner's authenticated agent context.")
    user = auth.get_user(g.user_id)
    if not user or user.get("status") != "active" or user.get("account_type") != auth.LOCAL_SINGLE_DEVICE_ACCOUNT_TYPE:
        raise ValueError("Skill discovery and proposals require the local owner account.")
    authorized = request_is_owner() if has_request_context() else getattr(g, "skill_owner_authorized", False) is True
    if not authorized:
        raise ValueError("This agent turn lacks verified local owner authority.")
    return storage.get_data_dir()


def inspect(args):
    directory = owner_directory()
    if not isinstance(args, dict):
        raise ValueError("Supply skill lookup fields as an object.")
    if "skill_id" in args:
        identity, version = args.get("skill_id"), args.get("version")
        if (set(args) != {"skill_id", "version"} or not isinstance(identity, str)
                or not re.fullmatch(r"[a-z][a-z0-9-]{0,47}", identity)
                or type(version) is not int or not 1 <= version < 2**63):
            raise ValueError("Supply a valid skill ID and exact positive version.")
        proposal = skill_proposals.read_proposal_for_preview(directory, identity, version)
        if proposal is None:
            raise ValueError("Skill version not found.")
        return {"proposal": proposal, "control": skill_proposals.read_skill_control(directory, identity),
                "execution_performed": False}
    offset = args.get("offset", 0)
    if set(args) - {"offset"} or type(offset) is not int or not 0 <= offset <= 999999999:
        raise ValueError("Use a nonnegative offset to list skill proposals.")
    return {**skill_proposals.list_proposals(directory, offset),
            "supported_capabilities": ["text.checklist", "notes.checklist"],
            "execution_performed": False}


def propose(args):
    directory = owner_directory()
    if not isinstance(args, dict) or set(args) != {"skill_id", "name", "description", "capability", "settings"}:
        raise ValueError("Supply only the five declarative proposal fields; approval is an owner action.")
    proposal, created = skill_proposals.submit_proposal(directory, {"schema_version": 1, **args})
    return {"proposal": proposal, "created": created,
            "control": skill_proposals.read_skill_control(directory, proposal["skill_id"]),
            "approval_changed": False, "execution_performed": False,
            "next_step": "The owner reviews new versions before use. Existing approval and disablement remain authoritative."}


def tool_result(function, args):
    try:
        return {"status": "ok", **function(args)}
    except ValueError as error:
        return {"status": "error", "message": str(error)}
    except (OSError, sqlite3.Error):
        return {"status": "error", "message": "Skill storage is unavailable; retry later."}
