"""Local laptop account pairing routes for the Android shared-memory backend."""

from flask import Blueprint, abort, current_app, g, jsonify, request

import auth
import device_pairing
from phone_drafts import discard_phone_drafts

pairing_bp = Blueprint("pairing", __name__, url_prefix="/api/pairing")


@pairing_bp.after_request
def prevent_credential_caching(response):
    response.headers["Cache-Control"] = "no-store"
    return response


def _active_local_account(user_id):
    user = auth.get_user(user_id)
    return bool(user and user.get("status") == "active"
                and user.get("account_type") == auth.LOCAL_SINGLE_DEVICE_ACCOUNT_TYPE)


def _require_pairing():
    if not device_pairing.enabled():
        abort(404)
    if not device_pairing.protected_connection(request):
        abort(403, description="Pairing requires HTTPS or a direct loopback connection")


def require_pairing_owner():
    _require_pairing()
    header = request.headers.get("Authorization", "")
    user_id = getattr(g, "user_id", None)
    if not device_pairing.direct_loopback(request) or not header.startswith("Bearer "):
        abort(403, description="Manage pairing from the laptop with its account bearer credential")
    token_user, _ = auth.get_user_by_token(header[7:].strip())
    if not token_user or token_user != user_id or not _active_local_account(user_id):
        abort(403, description="Pairing requires the existing local laptop account")
    return user_id


@pairing_bp.post("/code")
def issue():
    code, expires = device_pairing.issue_code(auth._ADMIN_DIR, require_pairing_owner())
    return jsonify({"code": code, "expires_at": expires}), 201


@pairing_bp.post("/redeem")
def redeem():
    _require_pairing()
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        abort(400, description="A JSON pairing request is required")
    name = body.get("name", "Android")
    if not isinstance(name, str) or not name.strip() or len(name) > 60 or not name.isprintable():
        abort(400, description="Enter a device name with 1 to 60 printable characters")
    device = device_pairing.redeem_code(auth._ADMIN_DIR, body.get("code"), name.strip(), _active_local_account)
    if not device:
        abort(401, description="The pairing code is invalid, used, or expired")
    return jsonify(device), 201


@pairing_bp.get("/devices")
def devices():
    return jsonify({"devices": device_pairing.list_phones(auth._ADMIN_DIR, require_pairing_owner())})


@pairing_bp.delete("/devices/<device_id>")
def revoke(device_id):
    user_id = require_pairing_owner()
    if not device_pairing.revoke_phone(auth._ADMIN_DIR, user_id, device_id):
        abort(404)
    discard_phone_drafts(user_id, device_id)
    return "", 204


@pairing_bp.put("/devices/<device_id>/replica")
def bind_replica(device_id):
    user_id = require_pairing_owner()
    from memory_replica import SyncError, replica_id
    from memory_sync_api import body, replica
    try:
        data = body()
    except SyncError as exc:
        abort(exc.status, description=str(exc))
    if set(data) != {"replica_id", "datasets"}:
        abort(400, description="Supply the peer replica_id and explicit datasets")
    try:
        peer = replica_id(data["replica_id"])
    except SyncError:
        abort(400, description="Invalid replica ID")
    datasets = data["datasets"]
    if (not isinstance(datasets, list) or not datasets
            or any(not isinstance(value, str) or value not in device_pairing.REPLICA_DATASETS for value in datasets)
            or len(set(datasets)) != len(datasets)):
        abort(400, description="Choose distinct supported datasets")
    core = replica()
    if peer == core.id:
        abort(400, description="Choose the independent phone replica ID")
    scopes = [value for value in device_pairing.REPLICA_DATASETS if value in datasets]
    try:
        grant = device_pairing.bind_replica(auth._ADMIN_DIR, user_id, device_id, peer, core.id, scopes)
    except ValueError:
        abort(409, description="Unbind before changing replica identities")
    if grant is None:
        abort(404)
    try:
        core.trust(peer)
    except SyncError as exc:
        abort(exc.status, description=str(exc))
    return jsonify(grant)


@pairing_bp.delete("/devices/<device_id>/replica")
def unbind_replica(device_id):
    user_id = require_pairing_owner()
    if not device_pairing.unbind_replica(auth._ADMIN_DIR, user_id, device_id):
        abort(404)
    return "", 204


@pairing_bp.post("/replica-code")
def issue_replica():
    user_id = require_pairing_owner()
    from memory_replica import SyncError, replica_id
    from memory_sync_api import body, replica
    try:
        data = body()
        if set(data) != {"replica_id", "datasets"}:
            abort(400, description="Supply the intended replica_id and explicit datasets")
        peer = replica_id(data["replica_id"])
        datasets = data["datasets"]
        if (not isinstance(datasets, list) or not datasets
                or any(not isinstance(value, str) or value not in device_pairing.REPLICA_DATASETS for value in datasets)
                or len(set(datasets)) != len(datasets)):
            abort(400, description="Choose distinct supported datasets")
        core = replica()
        core.trust(peer)
    except SyncError as exc:
        abort(exc.status, description=str(exc))
    scopes = [value for value in device_pairing.REPLICA_DATASETS if value in datasets]
    return jsonify(device_pairing.issue_replica_code(auth._ADMIN_DIR, user_id, peer, core.id, scopes)), 201


@pairing_bp.post("/replica-redeem")
def redeem_replica():
    _require_pairing()
    from memory_replica import SyncError, replica_id
    from memory_sync_api import body, replica
    try:
        data = body()
        if set(data) != {"code", "name", "replica_id"}:
            abort(400, description="Supply code, name and replica_id")
        peer = replica_id(data["replica_id"])
    except SyncError as exc:
        abort(exc.status, description=str(exc))
    name = data["name"]
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 60 or not name.isprintable():
        abort(400, description="Enter a printable device name")

    def active_binding(user_id, owner_id, peer_id):
        if not _active_local_account(user_id):
            return False
        with current_app.app_context():
            auth._set_user_context(user_id)
            identity = replica().identity()
            return identity["replica_id"] == owner_id and peer_id in identity["peers"]

    result = device_pairing.redeem_replica_code(auth._ADMIN_DIR, data["code"], name.strip(), peer, active_binding)
    if result is None:
        abort(401, description="The replica invitation is invalid, expired or no longer approved")
    return jsonify(result), 201
