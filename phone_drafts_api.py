"""Prepare and retrieve a call or SMS draft for review on a paired phone."""

import json
import re

from flask import Blueprint, abort, g, jsonify, request
from werkzeug.exceptions import HTTPException

import auth
import device_pairing
import phone_drafts
from pairing_api import require_pairing_owner

phone_drafts_bp = Blueprint("phone_drafts", __name__, url_prefix="/api/phone-drafts")
MAX_BODY_BYTES = 16 * 1024
COMMAND_HELP = ("Use /phone devices to find the phone ID, /phone call DEVICE_ID NUMBER, "
                "or /phone sms DEVICE_ID NUMBER followed by a new line and the draft text.")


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
    draft = _prepare_draft(user_id, body.get("device_id"), body.get("kind"), body.get("number"), body.get("message"))
    return jsonify(draft), 201


def _prepare_draft(user_id, device_id, kind, number, message):
    if not isinstance(device_id, str) or not re.fullmatch(r"[0-9a-f]{32}", device_id):
        abort(400, description="Choose a paired phone using its device ID.")
    if kind not in ("call", "sms"):
        abort(400, description="Choose a call or SMS draft.")
    if not isinstance(number, str) or len(number) > 48:
        abort(400, description="Enter a phone number.")
    number = re.sub(r"[ ().-]", "", number.strip())
    if not re.fullmatch(r"\+?[0-9]{3,15}", number):
        abort(400, description="Enter a phone number with 3 to 15 digits.")
    details = {"kind": kind, "number": number}
    if kind == "sms":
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
    return draft


def is_phone_command(text):
    return text.split(maxsplit=1)[:1] == ["/phone"]


def phone_draft_chat_response(text, *, has_attachment, remote_launcher):
    try:
        if remote_launcher:
            abort(400, description="Prepare phone drafts from the local laptop backend.")
        user_id = require_pairing_owner()
        if has_attachment:
            abort(400, description="Send phone draft commands without an attachment.")
        result = _execute_phone_command(user_id, text)
    except HTTPException as error:
        return jsonify({"kind": "phone_draft_command", "error": error.description}), error.code
    return jsonify({"kind": "phone_draft_command", **result})


def _execute_phone_command(user_id, text):
    header, separator, message = text.lstrip().partition("\n")
    words = header.split(maxsplit=3)
    if words == ["/phone"] and not message.strip():
        return {"reply": COMMAND_HELP}
    if words == ["/phone", "devices"] and not message.strip():
        devices = device_pairing.list_phones(auth._ADMIN_DIR, user_id)
        reply = "\n".join(f"{phone['name']} ({phone['id']})" for phone in devices) or "No phones are paired."
        return {"reply": reply, "devices": devices}
    if len(words) == 4:
        _, kind, device_id, number = words
        if (kind == "sms" and separator) or (kind == "call" and not message.strip()):
            draft = _prepare_draft(user_id, device_id, kind, number, message)
            label = "call" if kind == "call" else "SMS"
            return {"reply": f"Prepared a {label} draft for review on the paired phone.", "draft": draft}
    abort(400, description=COMMAND_HELP)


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
