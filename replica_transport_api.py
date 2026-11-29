"""Bound paired-device replica pages over the existing private TLS listener."""
from flask import Blueprint, abort, g, jsonify, request

import auth
import device_pairing
from memory_replica import SyncError, digest
from memory_sync_api import body, invalid, replica, refresh_index, storage_failed, DATASET_BODY
import re
import sqlite3

transport_bp = Blueprint("replica_transport", __name__, url_prefix="/api/replica-transport")
transport_bp.register_error_handler(SyncError, invalid)
transport_bp.register_error_handler(OSError, storage_failed)
transport_bp.register_error_handler(sqlite3.Error, storage_failed)


@transport_bp.before_request
def require_bound_phone():
    if request.method == "OPTIONS":
        return
    device_id = getattr(g, "paired_phone_id", None)
    if not device_id or not (request.environ.get(auth.PRIVATE_PAIRING_LAN) or device_pairing.direct_loopback(request)):
        abort(403, description="Use the private paired-device listener")
    grant = device_pairing.replica_grant(auth._ADMIN_DIR, g.user_id, device_id)
    authority = replica().identity()
    if (not grant or grant["owner_replica_id"] != authority["replica_id"]
            or grant["replica_id"] not in authority["peers"]):
        abort(403, description="The owner must bind this phone's replica before synchronization")
    g.replica_transport_grant = grant


@transport_bp.after_request
def no_store(response):
    response.headers["Cache-Control"] = "no-store"
    return response


def request_body(dataset=None):
    grant = g.replica_transport_grant
    if dataset is not None and dataset not in grant["datasets"]:
        abort(403, description="This dataset is outside the replica grant")
    value = body(DATASET_BODY)
    if value.get("replica_id") != grant["replica_id"]:
        abort(403, description="The request does not match the bound replica")
    return value


@transport_bp.post("/status")
def status():
    value = request_body()
    if set(value) != {"replica_id"}:
        raise SyncError("Supply only replica_id")
    grant = g.replica_transport_grant
    return jsonify({"protocol": 1, "replica_id": grant["owner_replica_id"],
                    "bound_replica_id": grant["replica_id"], "datasets": grant["datasets"]})


@transport_bp.post("/<dataset>/pull")
def pull(dataset):
    value = request_body(dataset)
    if set(value) - {"replica_id", "after", "snapshot"}:
        raise SyncError("Invalid pull fields")
    after, snapshot = value.get("after", ""), value.get("snapshot")
    if (not isinstance(after, str) or len(after) > 512
            or (snapshot is not None and (not isinstance(snapshot, str) or not re.fullmatch("[a-f0-9]{64}", snapshot)))):
        raise SyncError("Invalid export cursor or snapshot")
    if dataset == "core":
        if after:
            raise SyncError("Core memory has only one page")
        packet = replica().export()
        if snapshot is not None and snapshot != digest(packet):
            raise SyncError("Memory changed during export", 409)
        return jsonify({"bundle": packet, "snapshot": digest(packet), "next_cursor": None})
    return jsonify(replica(dataset).export_page(after, snapshot))


@transport_bp.post("/<dataset>/push")
def push(dataset):
    value = request_body(dataset)
    if set(value) != {"replica_id", "bundle"} or not isinstance(value["bundle"], dict):
        raise SyncError("Supply replica_id and bundle")
    if value["bundle"].get("replica_id") != g.replica_transport_grant["replica_id"]:
        abort(403, description="The bundle does not match the bound replica")
    store = replica(None if dataset == "core" else dataset)
    result = store.receive(value["bundle"])
    refresh_index(None if dataset == "core" else dataset)
    return jsonify(result)
