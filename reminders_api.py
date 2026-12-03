"""Authenticated reminder CRUD and notification-consumer delivery boundary."""
import json
import sqlite3

from flask import Blueprint, abort, g, has_app_context, jsonify, request

import storage
from reminders import ReminderError, ReminderStore

reminders_bp = Blueprint("reminders", __name__, url_prefix="/api/reminders")


def require_account():
    if (not request.headers.get("Authorization", "").startswith("Bearer ")
            or not getattr(g, "user_data_dir", None)):
        abort(401)


@reminders_bp.before_request
def guard():
    require_account()


@reminders_bp.after_request
def private_response(response):
    response.headers["Cache-Control"] = "no-store"
    return response


@reminders_bp.errorhandler(ReminderError)
def reminder_error(error):
    return jsonify({"error": str(error)}), error.status


@reminders_bp.errorhandler(sqlite3.Error)
def storage_error(error):
    return jsonify({"error": "Reminder storage is unavailable; retry when ready"}), 503


def active_commitments():
    import core
    return {item["id"] for item in core.parse_commitments(include_done=False)}


def store():
    if not has_app_context() or not getattr(g, "user_data_dir", None):
        abort(401)
    return ReminderStore(storage.get_data_dir(), active_commitments=active_commitments)


def body(allowed):
    if not request.is_json:
        abort(415)
    raw = request.stream.read(16385)
    if len(raw) > 16384:
        abort(413)
    try:
        value = json.loads(raw)
    except (ValueError, RecursionError):
        raise ReminderError("Expected a JSON reminder object") from None
    if not isinstance(value, dict) or set(value) - set(allowed):
        raise ReminderError("Use only the documented reminder fields")
    return value


def schedule_fields(value):
    return value.get("title"), value.get("local_time"), value.get("timezone")


@reminders_bp.post("")
def create():
    data = body({"title", "local_time", "timezone", "fold", "commitment_id"})
    return jsonify(store().create(*schedule_fields(data), fold=data.get("fold"),
                                 commitment_id=data.get("commitment_id"))), 201


@reminders_bp.get("")
def listing():
    offset = request.args.get("offset", "0")
    if not offset.isascii() or not offset.isdecimal() or len(offset) > 9:
        raise ReminderError("Use a nonnegative numeric offset")
    return jsonify(store().list(int(offset)))


@reminders_bp.get("/next-wake")
def next_wake():
    return jsonify(store().next_wake())


@reminders_bp.get("/<uuid:identity>")
def read(identity):
    return jsonify(store().read(str(identity)))


@reminders_bp.put("/<uuid:identity>")
def edit(identity):
    data = body({"revision", "title", "local_time", "timezone", "fold"})
    return jsonify(store().edit(str(identity), data.get("revision"), *schedule_fields(data), fold=data.get("fold")))


@reminders_bp.post("/<uuid:identity>/cancel")
def cancel(identity):
    data = body({"revision"})
    return jsonify(store().cancel(str(identity), data.get("revision")))


def consumer():
    return "phone:" + g.paired_phone_id if getattr(g, "paired_phone_id", None) else "local-owner"


@reminders_bp.post("/deliveries/claim")
def claim():
    body(set())
    return jsonify(store().claim(consumer()))


@reminders_bp.post("/<uuid:identity>/ack")
def acknowledge(identity):
    data = body({"delivery_id", "lease_token"})
    return jsonify(store().acknowledge(str(identity), consumer(), data.get("delivery_id"), data.get("lease_token")))
