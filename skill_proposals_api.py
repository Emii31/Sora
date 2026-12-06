"""Read and submit pending skills with the laptop owner's account."""

import json
from hashlib import sha256
import sqlite3

from flask import Blueprint, abort, g, jsonify, request

import auth
from checklist_skill import format_checklist
from device_pairing import direct_loopback
import skill_proposals
import storage

skill_proposals_bp = Blueprint("skill_proposals", __name__, url_prefix="/api/skill-proposals")
MAX_BODY_BYTES = 8192
CHECKLIST_EXAMPLE = "Pack a charger\nBring a notebook"


@skill_proposals_bp.before_request
def require_laptop_owner():
    header = request.headers.get("Authorization", "")
    if not direct_loopback(request) or not header.startswith("Bearer "):
        abort(403, description="Manage skill proposals on this device with its local owner credential.")
    user_id, account = auth.get_user_by_token(header[7:].strip())
    if not user_id or user_id != g.user_id or account.get("account_type") != auth.LOCAL_SINGLE_DEVICE_ACCOUNT_TYPE:
        abort(403, description="Manage skill proposals with the existing local owner account.")


@skill_proposals_bp.errorhandler(sqlite3.Error)
def database_unavailable(error):
    return jsonify({"error": "Skill storage is unavailable; retry the same request when ready."}), 503


def _read_body(max_bytes=MAX_BODY_BYTES):
    if not request.is_json:
        abort(415)
    raw = request.stream.read(max_bytes + 1)
    if len(raw) > max_bytes:
        abort(413)
    try:
        return json.loads(raw)
    except (ValueError, RecursionError):
        abort(400, description="Expected a JSON skill proposal.")


@skill_proposals_bp.post("")
def submit():
    body = _read_body()
    try:
        proposal, created = skill_proposals.submit_proposal(storage.get_data_dir(), body)
    except ValueError as error:
        abort(400, description=str(error))
    return jsonify(proposal), 201 if created else 200


@skill_proposals_bp.get("")
def list_all():
    offset = request.args.get("offset", "0")
    if not offset.isascii() or not offset.isdecimal() or len(offset) > 9:
        abort(400, description="Use a nonnegative numeric offset.")
    return jsonify(skill_proposals.list_proposals(storage.get_data_dir(), int(offset)))


@skill_proposals_bp.get("/review")
def review_all():
    offset = request.args.get("offset", "0")
    if not offset.isascii() or not offset.isdecimal() or len(offset) > 9:
        abort(400, description="Use a nonnegative numeric offset.")
    return jsonify(skill_proposals.review_page(storage.get_data_dir(), int(offset)))


def _version_number(version):
    if not version.isascii() or not version.isdecimal() or len(version) > 19:
        abort(404)
    version = int(version)
    if not 1 <= version < 2**63:
        abort(404)
    return version


@skill_proposals_bp.get("/<skill_id>/<version>")
def read(skill_id, version):
    proposal = skill_proposals.read_proposal(storage.get_data_dir(), skill_id, _version_number(version))
    if proposal is None:
        abort(404)
    return jsonify(proposal)


@skill_proposals_bp.post("/<skill_id>/<version>/approve")
def approve(skill_id, version):
    version = _version_number(version)
    body = _read_body()
    if not isinstance(body, dict) or body.keys() != {"digest", "confirm"} or body["confirm"] is not True:
        abort(400, description="Confirm approval explicitly and include the reviewed proposal digest.")
    try:
        proposal = skill_proposals.approve_proposal(storage.get_data_dir(), skill_id, version, body["digest"])
    except skill_proposals.ApprovalConflict as error:
        abort(409, description=str(error))
    except ValueError as error:
        abort(400, description=str(error))
    if proposal is None:
        abort(404)
    return jsonify(proposal)


@skill_proposals_bp.post("/<skill_id>/<version>/run")
def run(skill_id, version):
    version = _version_number(version)
    body = _read_body(64 * 1024)
    return jsonify(execute_reviewed_skill(skill_id, version, body))


def execute_reviewed_skill(skill_id, version, body):
    """Shared executor; callers must first enforce the local owner guard."""
    if not isinstance(body, dict) or body.keys() not in ({"digest", "text"}, {"digest", "text", "request_id"}):
        abort(400, description="Supply the approved proposal digest and the text to format.")
    try:
        proposal = skill_proposals.read_approved_proposal(storage.get_data_dir(), skill_id, version, body["digest"])
        if proposal is None:
            abort(404)
        if proposal["capability"] == "notes.checklist":
            from note_skill import save_checklist
            return save_checklist(storage.get_data_dir(), skill_id, version, body["digest"],
                                  body["text"], body.get("request_id"))
        if proposal["capability"] != "text.checklist" or "request_id" in body:
            abort(409, description="The approved capability is unavailable.")
        markdown = format_checklist(body["text"], proposal["settings"]["heading"])
    except skill_proposals.ApprovalConflict as error:
        abort(409, description=str(error))
    except ValueError as error:
        abort(400, description=str(error))
    return {"skill_id": skill_id, "version": version, "digest": proposal["digest"], "markdown": markdown}


@skill_proposals_bp.get("/<skill_id>/<version>/preview")
def preview(skill_id, version):
    version = _version_number(version)
    return jsonify(preview_reviewed_skill(skill_id, version))


@skill_proposals_bp.post("/<skill_id>/<version>/preview-input")
def preview_input(skill_id, version):
    """Format the exact owner input without executing or recording a run."""
    body = _read_body(64 * 1024)
    if not isinstance(body, dict) or body.keys() != {"digest", "text"}:
        abort(400, description="Supply the approved digest and exact checklist input.")
    try:
        proposal = skill_proposals.read_approved_proposal(storage.get_data_dir(), skill_id, _version_number(version), body["digest"])
        if proposal is None:
            abort(404)
        if proposal["capability"] not in {"text.checklist", "notes.checklist"}:
            abort(409, description="The approved capability is unavailable.")
        markdown = format_checklist(body["text"], proposal["settings"]["heading"])
        input_digest = sha256(body["text"].encode("utf-8")).hexdigest()
    except skill_proposals.ApprovalConflict as error:
        abort(409, description=str(error))
    except ValueError as error:
        abort(400, description=str(error))
    return jsonify({"skill_id": skill_id, "version": proposal["version"], "digest": proposal["digest"],
                    "capability": proposal["capability"], "synthetic": False,
                    "input_sha256": input_digest, "markdown": markdown,
                    "side_effects": ["personal_note.create"] if proposal["capability"] == "notes.checklist" else [],
                    **({"note_title": proposal["settings"]["title"]} if proposal["capability"] == "notes.checklist" else {})})


def preview_reviewed_skill(skill_id, version):
    try:
        proposal = skill_proposals.read_proposal_for_preview(storage.get_data_dir(), skill_id, version)
    except skill_proposals.ApprovalConflict as error:
        abort(409, description=str(error))
    if proposal is None:
        abort(404)
    if proposal["capability"] not in {"text.checklist", "notes.checklist"}:
        abort(409, description="The proposed capability is unavailable.")
    return {
        "skill_id": skill_id, "version": version, "digest": proposal["digest"],
        "status": proposal["status"], "capability": proposal["capability"], "synthetic": True,
        "sample_text": CHECKLIST_EXAMPLE,
        "markdown": format_checklist(CHECKLIST_EXAMPLE, proposal["settings"]["heading"]),
        "side_effects": ["personal_note.create"] if proposal["capability"] == "notes.checklist" else [],
        **({"note_title": proposal["settings"]["title"]} if proposal["capability"] == "notes.checklist" else {}),
    }


@skill_proposals_bp.get("/<skill_id>/control")
def read_control(skill_id):
    control = skill_proposals.read_skill_control(storage.get_data_dir(), skill_id)
    if control is None:
        abort(404)
    return jsonify(control)


@skill_proposals_bp.put("/<skill_id>/control")
def update_control(skill_id):
    body = _read_body()
    common_fields = {"mode", "confirm", "revision"}
    if not isinstance(body, dict) or body.get("confirm") is not True:
        abort(400, description="Confirm the skill control change explicitly.")
    revision = body.get("revision")
    if type(revision) is not int or not 0 <= revision < 2**63:
        abort(400, description="Supply the current control revision.")
    if body.get("mode") == "disabled" and body.keys() == common_fields:
        selection = None
    elif body.get("mode") == "selected" and body.keys() == common_fields | {"version", "digest"}:
        version = body["version"]
        if type(version) is not int or not 1 <= version < 2**63:
            abort(400, description="Supply the approved version number.")
        selection = (version, body["digest"])
    else:
        abort(400, description="Choose disabled mode or supply the selected version and digest.")
    try:
        control = skill_proposals.set_skill_control(storage.get_data_dir(), skill_id, revision, selection)
    except skill_proposals.ApprovalConflict as error:
        abort(409, description=str(error))
    except ValueError as error:
        abort(400, description=str(error))
    if control is None:
        abort(404)
    return jsonify(control)
