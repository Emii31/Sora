"""Read and submit pending skills with the laptop owner's account."""

import json

from flask import Blueprint, abort, g, jsonify, request

import auth
from device_pairing import direct_loopback
import skill_proposals
import storage

skill_proposals_bp = Blueprint("skill_proposals", __name__, url_prefix="/api/skill-proposals")
MAX_BODY_BYTES = 8192


@skill_proposals_bp.before_request
def require_laptop_owner():
    header = request.headers.get("Authorization", "")
    if not direct_loopback(request) or not header.startswith("Bearer "):
        abort(403, description="Manage skill proposals from the laptop with its local account credential.")
    user_id, account = auth.get_user_by_token(header[7:].strip())
    if not user_id or user_id != g.user_id or account.get("account_type") != auth.LOCAL_SINGLE_DEVICE_ACCOUNT_TYPE:
        abort(403, description="Manage skill proposals with the existing local laptop account.")


@skill_proposals_bp.post("")
def submit():
    if not request.is_json:
        abort(415)
    raw = request.stream.read(MAX_BODY_BYTES + 1)
    if len(raw) > MAX_BODY_BYTES:
        abort(413)
    try:
        body = json.loads(raw)
    except (ValueError, RecursionError):
        abort(400, description="Expected a JSON skill proposal.")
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


@skill_proposals_bp.get("/<skill_id>/<version>")
def read(skill_id, version):
    if not version.isascii() or not version.isdecimal() or len(version) > 19:
        abort(404)
    version = int(version)
    if not 1 <= version < 2**63:
        abort(404)
    proposal = skill_proposals.read_proposal(storage.get_data_dir(), skill_id, version)
    if proposal is None:
        abort(404)
    return jsonify(proposal)
