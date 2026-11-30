"""Pinned-CA invitation enrollment with private, resumable credential publication."""
from contextlib import closing, contextmanager
import fcntl
import hashlib
import hmac
from http.client import HTTPSConnection
import json
import os
from pathlib import Path
import re
import ssl
import stat
import tempfile
import time

from memory_replica import replica_id
from replica_transport import Peer, SCOPES, private_origin, read_profile, validate_profile


class EnrollmentError(ValueError):
    pass


def certificate_data(path):
    with Path(path).open("rb") as stream:
        data = stream.read(128 * 1024 + 1)
    if len(data) > 128 * 1024:
        raise EnrollmentError("CA file is too large")
    return _certificate_text(data.decode("ascii"))


def _certificate_text(pem):
    if not isinstance(pem, str) or len(pem) > 128 * 1024:
        raise EnrollmentError("Invalid CA certificate")
    pem = pem.strip()
    if pem.count("-----BEGIN CERTIFICATE-----") != 1 or pem.count("-----END CERTIFICATE-----") != 1:
        raise EnrollmentError("Select exactly one independently verified CA certificate")
    der = ssl.PEM_cert_to_DER_cert(pem)
    return pem + "\n", hashlib.sha256(der).hexdigest()


def private_json(path, limit):
    if not Path(path).is_file() or stat.S_IMODE(Path(path).stat().st_mode) & 0o077:
        raise EnrollmentError("Use an owner-only file")
    with Path(path).open("rb") as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise EnrollmentError("Enrollment state is too large")
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise EnrollmentError("Invalid enrollment state")
    return value


def invitation(path):
    value = private_json(path, 16384)
    return validate_invitation(value)


def validate_invitation(value):
    if set(value) != {"version", "code", "expires_at", "replica_id", "owner_replica_id", "datasets"}:
        raise EnrollmentError("Invalid invitation fields")
    if type(value["version"]) is not int or value["version"] != 1:
        raise EnrollmentError("Unsupported invitation")
    if (not isinstance(value["code"], str) or not re.fullmatch(r"[A-Za-z0-9_-]{32}", value["code"])
            or type(value["expires_at"]) is not int or value["expires_at"] <= time.time()):
        raise EnrollmentError("The invitation is invalid or expired; request a new one")
    replica_id(value["replica_id"])
    replica_id(value["owner_replica_id"])
    scopes = value["datasets"]
    if (not isinstance(scopes, list) or not scopes or any(not isinstance(key, str) or key not in SCOPES for key in scopes)
            or len(set(scopes)) != len(scopes) or value["replica_id"] == value["owner_replica_id"]):
        raise EnrollmentError("Invalid invitation permissions")
    return value


def atomic_private(path, data):
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".sora-enroll-", delete=False) as stream:
            temporary = stream.name
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, path)
        descriptor = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)
    finally:
        if temporary is not None:
            os.unlink(temporary)


@contextmanager
def output_lock(output):
    output.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    descriptor = os.open(str(output) + ".lock", os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        details = os.fstat(descriptor)
        if details.st_uid != os.getuid() or stat.S_IMODE(details.st_mode) & 0o077:
            raise EnrollmentError("Enrollment lock must be private to this owner")
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise EnrollmentError("Another enrollment is using this output") from None
        yield
    finally:
        os.close(descriptor)


def redeem(origin, pem, code, name, local_id):
    host, port = private_origin(origin)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.load_verify_locations(cadata=pem)
    with closing(HTTPSConnection(host, port, context=context, timeout=15)) as connection:
        connection.request("POST", "/api/pairing/replica-redeem", json.dumps({
            "code": code, "name": name, "replica_id": local_id}), headers={"Content-Type": "application/json"})
        with connection.getresponse() as response:
            if response.status != 201:
                raise EnrollmentError("The peer rejected enrollment; verify the invitation and approval")
            raw = response.read(16385)
            if len(raw) > 16384:
                raise EnrollmentError("Invalid enrollment response")
            result = json.loads(raw)
            if not isinstance(result, dict):
                raise EnrollmentError("Invalid enrollment response")
            return result


def _identity(local, expected):
    value = local("GET", "identity")
    if not isinstance(value, dict) or value.get("replica_id") != expected:
        raise EnrollmentError("Select the local account named in the invitation")
    return value


def _finish(output, local):
    pending = Path(str(output) + ".pending")
    state = private_json(pending, 256 * 1024)
    if set(state) != {"version", "profile", "ca_pem", "ca_sha256"} or type(state["version"]) is not int or state["version"] != 1:
        raise EnrollmentError("Invalid pending enrollment")
    profile = validate_profile(state["profile"], output)
    target_ca = Path(str(output) + ".ca.pem")
    if profile["ca_file"] != str(target_ca) or not isinstance(state["ca_pem"], str):
        raise EnrollmentError("Pending enrollment paths do not match the selected output")
    normalized_pem, fingerprint = _certificate_text(state["ca_pem"])
    if fingerprint != state["ca_sha256"] or normalized_pem != state["ca_pem"]:
        raise EnrollmentError("Pending CA certificate was changed")
    _identity(local, profile["local_replica_id"])
    if output.is_symlink() or (os.path.lexists(output) and read_profile(output) != profile):
        raise EnrollmentError("Existing profile differs; it will not be replaced")
    pem = state["ca_pem"].encode("ascii")
    if os.path.lexists(target_ca):
        if target_ca.is_symlink() or target_ca.read_bytes() != pem:
            raise EnrollmentError("Existing CA differs; it will not be replaced")
    else:
        atomic_private(target_ca, pem)
    if not os.path.lexists(output):
        atomic_private(output, (json.dumps(profile, indent=2) + "\n").encode("utf-8"))
    scopes = Peer(profile).status()
    _identity(local, profile["local_replica_id"])
    local("POST", "peers", {"replica_id": profile["remote_replica_id"]})
    pending.unlink()
    return {"ok": True, "datasets": scopes}


def enroll(local, invite_file, origin, ca_file, expected_sha256, output, name="Sora phone"):
    output = Path(output).absolute()
    pem, fingerprint = certificate_data(ca_file)
    if not isinstance(expected_sha256, str):
        raise EnrollmentError("Supply the independently verified CA fingerprint")
    expected = expected_sha256.replace(":", "").strip().lower()
    if not re.fullmatch(r"[a-f0-9]{64}", expected) or not hmac.compare_digest(fingerprint, expected):
        raise EnrollmentError("CA fingerprint mismatch; no invitation was redeemed")
    private_origin(origin)
    invite = invitation(invite_file)
    if not isinstance(name, str) or not 1 <= len(name.strip()) <= 60 or not name.isprintable():
        raise EnrollmentError("Use a printable device name")
    identity = _identity(local, invite["replica_id"])
    if invite["owner_replica_id"] not in identity["peers"] and len(identity["peers"]) >= 32:
        raise EnrollmentError("Review existing peers before enrolling another")
    with output_lock(output):
        if any(os.path.lexists(path) for path in (output, Path(str(output) + ".pending"), Path(str(output) + ".ca.pem"))):
            raise EnrollmentError("Enrollment output already exists; resume it or choose a new path")
        response = redeem(origin, pem, invite["code"], name.strip(), invite["replica_id"])
        if (response.get("replica_id") != invite["replica_id"] or response.get("owner_replica_id") != invite["owner_replica_id"]
                or response.get("datasets") != invite["datasets"]):
            raise EnrollmentError("The returned grant does not match the approved invitation")
        profile = validate_profile({"version": 1, "origin": origin, "token": response.get("token"),
            "local_replica_id": invite["replica_id"], "remote_replica_id": invite["owner_replica_id"],
            "ca_file": str(output) + ".ca.pem"}, output)
        state = {"version": 1, "profile": profile, "ca_pem": pem, "ca_sha256": fingerprint}
        atomic_private(Path(str(output) + ".pending"), (json.dumps(state) + "\n").encode("utf-8"))
        return _finish(output, local)


def resume(local, output):
    output = Path(output).absolute()
    with output_lock(output):
        if Path(str(output) + ".pending").exists():
            return _finish(output, local)
        profile = read_profile(output)
        identity = _identity(local, profile["local_replica_id"])
        if profile["remote_replica_id"] not in identity["peers"]:
            raise EnrollmentError("No pending enrollment exists for this unapproved peer")
        return {"ok": True, "datasets": Peer(profile).status()}
