"""Prepare and retrieve a call or SMS draft for review on a paired phone."""

import json
import re

from flask import Blueprint, abort, g, jsonify, request

import auth
import phone_drafts
from pairing_api import require_pairing_owner

phone_drafts_bp = Blueprint("phone_drafts", __name__, url_prefix="/api/phone-drafts")
MAX_BODY_BYTES = 16 * 1024


def _draft_body():
    if not request.is_json:
        abort(415)
    raw = request.stream.read(MAX_BODY_BYTES + 1)
    if len(raw) > MAX_BODY_BYTES:
        abort(413)
    try:
        body = json.loads(raw)
    except (ValueError, RecursionError):
        abort(400, description="Expected a JSON draft.")
    if not isinstance(body, dict):
        abort(400, description="Expected a JSON draft.")
    return body


@phone_drafts_bp.post("")
def create_draft():
    user_id = require_pairing_owner()
    body = _draft_body()
    device_id = body.get("device_id")
    if not isinstance(device_id, str) or not re.fullmatch(r"[0-9a-f]{32}", device_id):
        abort(400, description="Choose a paired phone using its device ID.")
    kind = body.get("kind")
    if kind not in ("call", "sms"):
        abort(400, description="Choose a call or SMS draft.")
    number = body.get("number")
    if not isinstance(number, str) or len(number) > 48:
        abort(400, description="Enter a phone number.")
    number = re.sub(r"[ ().-]", "", number.strip())
    if not re.fullmatch(r"\+?[0-9]{3,15}", number):
        abort(400, description="Enter a phone number with 3 to 15 digits.")
    details = {"kind": kind, "number": number}
    if kind == "sms":
        message = body.get("message")
        if not isinstance(message, str) or len(message) > 1000 or not message.strip() or "\0" in message:
            abort(400, description="Enter an SMS draft with 1 to 1,000 characters.")
        try:
            message.encode("utf-8")
        except UnicodeEncodeError:
            abort(400, description="Enter valid Unicode text for the SMS draft.")
        details["message"] = message
    try:
        draft = phone_drafts.queue_draft(auth._ADMIN_DIR, user_id, device_id, details)
    except OverflowError as error:
        abort(429, description=str(error))
    if draft is None:
        abort(404, description="Paired phone not found.")
    return jsonify(draft), 201


def _require_paired_phone():
    if not request.environ.get(auth.PRIVATE_PAIRING_LAN) or not getattr(g, "paired_phone_id", None):
        abort(403, description="Open drafts on the paired phone through private HTTPS.")


@phone_drafts_bp.get("")
def list_drafts():
    _require_paired_phone()
    return jsonify({"drafts": phone_drafts.drafts_for_phone(g.user_id, g.paired_phone_id)})


@phone_drafts_bp.delete("/<uuid:draft_id>")
def dismiss_draft(draft_id):
    _require_paired_phone()
    if not phone_drafts.dismiss_draft(g.user_id, g.paired_phone_id, str(draft_id)):
        abort(404)
    return "", 204
