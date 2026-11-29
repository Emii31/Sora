"""Account-owner routes for portable, offline core-memory replica bundles."""
import json
from contextlib import closing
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
DATASET_BODY = 2 * 1024 * 1024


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


def replica(dataset=None):
    root = Path(storage.get_data_dir())
    core = MemoryReplica(root / "memory_replica.sqlite3")
    if dataset is None:
        return core
    from memory_sync_adapters import ADAPTERS
    if dataset not in ADAPTERS:
        raise SyncError("Unknown memory dataset", 404)
    authority = core.identity()
    return MemoryReplica(root / f"memory_replica_{dataset}.sqlite3", ADAPTERS[dataset](),
                         identity=authority["replica_id"], peers=authority["peers"])


def body(limit=MAX_BODY):
    if not request.is_json:
        abort(415)
    raw = request.stream.read(limit + 1)
    if len(raw) > limit:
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


@sync_bp.post("/datasets/<dataset>/export")
def export_dataset(dataset):
    data = body()
    if set(data) - {"after", "snapshot"}:
        raise SyncError("Supply only after and snapshot for paged export")
    after = data.get("after", "")
    version = data.get("snapshot")
    if (not isinstance(after, str) or len(after) > 512
            or (version is not None and (not isinstance(version, str) or not re.fullmatch("[a-f0-9]{64}", version)))):
        raise SyncError("Invalid export cursor or snapshot")
    return jsonify(replica(dataset).export_page(after, version))


@sync_bp.post("/datasets/<dataset>/import")
def import_dataset(dataset):
    result = replica(dataset).receive(body(DATASET_BODY))
    refresh_index(dataset)
    return jsonify(result)


def refresh_index(dataset):
    if dataset in {"archive", "journals"}:
        import memory_router
        if not memory_router.regenerate_index_md():
            raise SyncError("Memory was imported; retry to rebuild its derived index", 503)
        replica(dataset).index_complete()


def recover_account_imports():
    """Finish saved import intents before ordinary account readers/writers run."""
    root = Path(storage.get_data_dir())
    for dataset in (None, "notes", "archive", "journals"):
        name = "memory_replica.sqlite3" if dataset is None else f"memory_replica_{dataset}.sqlite3"
        path = root / name
        if not path.exists():
            continue
        with closing(sqlite3.connect(path.absolute().as_uri() + "?mode=ro", uri=True)) as db:
            pending = db.execute("SELECT 1 FROM applications LIMIT 1").fetchone()
            index = db.execute("SELECT 1 FROM metadata WHERE key='index_pending' AND value='1'").fetchone()
        if pending or index:
            replica(dataset).recover_pending()
            refresh_index(dataset)


@sync_bp.get("/datasets/<dataset>/conflicts")
def dataset_conflicts(dataset):
    after = request.args.get("after", "")
    if after and not re.fullmatch("[a-f0-9]{64}", after):
        raise SyncError("Invalid conflict cursor")
    values = [item for item in replica(dataset).conflicts() if item["id"] > after]
    return jsonify({"conflicts": values[:4], "next_cursor": values[3]["id"] if len(values) > 4 else None})


@sync_bp.post("/datasets/<dataset>/resolve")
def resolve_dataset(dataset):
    data = body()
    if set(data) != {"id", "expected_version", "choice"}:
        raise SyncError("Supply id, expected_version and choice")
    for key in ("id", "expected_version"):
        if not isinstance(data[key], str) or not re.fullmatch("[a-f0-9]{64}", data[key]):
            raise SyncError("Invalid conflict ID or version")
    result = replica(dataset).resolve(data["id"], data["expected_version"], data["choice"])
    refresh_index(dataset)
    return jsonify(result)
