"""Account-owner routes for portable, offline core-memory replica bundles."""
import json
from pathlib import Path
import re
import sqlite3

from flask import Blueprint, abort, g, jsonify, request

import auth
import device_pairing
import storage
from memory_replica import MemoryReplica, SyncError

sync_bp = Blueprint("memory_sync", __name__, url_prefix="/api/memory-sync")
MAX_BODY = 128 * 1024


@sync_bp.before_request
def require_owner():
    if request.method == "OPTIONS":
        return
    header = request.headers.get("Authorization", "")
    if not header.startswith("Bearer ") or not getattr(g, "user_data_dir", None):
        abort(401)
    uid, _ = auth.get_user_by_token(header[7:].strip())
    if not uid or uid != g.user_id:
        abort(403, description="Use this device's local account credential")
    if not device_pairing.direct_loopback(request):
        abort(403, description="Replica exchange is managed through the local backend")


@sync_bp.after_request
def no_cache(response):
    response.headers["Cache-Control"] = "no-store"
    return response


@sync_bp.errorhandler(SyncError)
def invalid(error):
    return jsonify({"ok": False, "error": str(error)}), error.status


@sync_bp.errorhandler(OSError)
@sync_bp.errorhandler(sqlite3.Error)
def storage_failed(error):
    return jsonify({"ok": False, "error": "Memory storage is unavailable; retry the same operation"}), 503


def replica():
    return MemoryReplica(Path(storage.get_data_dir()) / "memory_replica.sqlite3")


def body():
    if not request.is_json:
        abort(415)
    raw = request.stream.read(MAX_BODY + 1)
    if len(raw) > MAX_BODY:
        abort(413)
    try:
        data = json.loads(raw)
    except (ValueError, UnicodeError, RecursionError):
        raise SyncError("A valid JSON object is required") from None
    if not isinstance(data, dict):
        raise SyncError("A JSON object is required")
    return data


@sync_bp.get("/identity")
def identity():
    return jsonify(replica().identity())


@sync_bp.post("/peers")
def trust():
    data = body()
    if set(data) != {"replica_id"}:
        raise SyncError("Supply only the other device's replica_id")
    replica().trust(data["replica_id"])
    return jsonify({"ok": True})


@sync_bp.delete("/peers/<peer>")
def untrust(peer):
    replica().untrust(peer)
    return "", 204


@sync_bp.post("/export")
def export():
    # POST makes collection of private memory an explicit action.
    if body():
        raise SyncError("Export requires an empty JSON object")
    return jsonify(replica().export())


@sync_bp.post("/import")
def receive():
    return jsonify(replica().receive(body()))


@sync_bp.get("/conflicts")
def conflicts():
    return jsonify({"conflicts": replica().conflicts()})


@sync_bp.post("/resolve")
def resolve():
    data = body()
    if set(data) != {"id", "expected_version", "choice"}:
        raise SyncError("Supply id, expected_version and choice")
    for key in ("id", "expected_version"):
        if not isinstance(data[key], str) or not re.fullmatch("[a-f0-9]{64}", data[key]):
            raise SyncError("Use the conflict ID and version returned by the review endpoint")
    return jsonify(replica().resolve(data["id"], data["expected_version"], data["choice"]))
