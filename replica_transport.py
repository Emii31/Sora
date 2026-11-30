"""Explicit paired-replica synchronization; verified TLS and no background service."""
from contextlib import closing
from http.client import HTTPSConnection, IncompleteRead, RemoteDisconnected
import ipaddress
import json
from pathlib import Path
import re
import ssl
import stat
from urllib.parse import urlsplit

from memory_replica import digest, replica_id

SCOPES = {"core": "core-memory", "notes": "personal-notes", "archive": "archival-memory", "journals": "journals"}
PRIVATE_NETWORKS = tuple(ipaddress.IPv4Network(value) for value in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))
MAX_REPLY = 8 * 1024 * 1024
MAX_COLLECTION = 32 * 1024 * 1024


class TransportError(ValueError):
    def __init__(self, message, *, retryable=False):
        super().__init__(message)
        self.retryable = retryable


def read_profile(path):
    path = Path(path)
    if not path.is_file() or stat.S_IMODE(path.stat().st_mode) & 0o077:
        raise TransportError("Use an owner-only peer profile file")
    with path.open("rb") as stream:
        data = stream.read(8193)
    if len(data) > 8192:
        raise TransportError("Peer profile is too large")
    value = json.loads(data)
    return validate_profile(value, path)


def validate_profile(value, path):
    """Validate a profile before publishing a newly enrolled credential."""
    path = Path(path)
    if not isinstance(value, dict) or set(value) != {"version", "origin", "token", "local_replica_id", "remote_replica_id", "ca_file"}:
        raise TransportError("Invalid peer profile fields")
    if type(value["version"]) is not int or value["version"] != 1:
        raise TransportError("Unsupported peer profile version")
    replica_id(value["local_replica_id"])
    replica_id(value["remote_replica_id"])
    if value["local_replica_id"] == value["remote_replica_id"]:
        raise TransportError("Peer replicas must be independent")
    if not isinstance(value["token"], str) or not re.fullmatch(r"sora-phone-[A-Za-z0-9_-]{43}", value["token"]):
        raise TransportError("Use this phone's scoped pairing credential")
    if not isinstance(value["ca_file"], str) or not value["ca_file"]:
        raise TransportError("A per-origin CA file is required")
    ca = Path(value["ca_file"])
    value["ca_file"] = str(ca if ca.is_absolute() else path.parent / ca)
    return value


def private_origin(value):
    if not isinstance(value, str) or len(value) > 512 or any(character.isspace() for character in value):
        raise TransportError("Use a private HTTPS origin")
    try:
        origin = urlsplit(value)
        address = ipaddress.ip_address(origin.hostname or "")
        port = 443 if origin.port is None else origin.port
    except ValueError:
        raise TransportError("Use a private numeric HTTPS origin") from None
    permitted = address.is_loopback or (isinstance(address, ipaddress.IPv4Address) and any(address in network for network in PRIVATE_NETWORKS))
    if (origin.scheme != "https" or not permitted or origin.username is not None or origin.password is not None
            or origin.path not in {"", "/"} or origin.query or origin.fragment or not 1 <= port <= 65535):
        raise TransportError("Use a private HTTPS origin without credentials, path or query")
    return str(address), port


class Peer:
    def __init__(self, profile):
        self.profile = profile
        self.host, self.port = private_origin(profile["origin"])
        self.context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        self.context.minimum_version = ssl.TLSVersion.TLSv1_2
        self.context.load_verify_locations(cafile=profile["ca_file"])

    def request(self, route, payload):
        try:
            return self._request(route, payload)
        except ssl.SSLError:
            # Certificate and TLS failures require review, never automatic retry.
            raise
        except (OSError, IncompleteRead, RemoteDisconnected):
            raise TransportError("Peer connection interrupted", retryable=True) from None

    def _request(self, route, payload):
        raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        with closing(HTTPSConnection(self.host, self.port, context=self.context, timeout=15)) as connection:
            connection.request("POST", "/api/replica-transport/" + route, raw, headers={
                "Authorization": "Bearer " + self.profile["token"], "Content-Type": "application/json"})
            with connection.getresponse() as response:
                if response.status != 200:
                    raise TransportError(f"Peer rejected the request (HTTP {response.status}); check pairing, grant or snapshot",
                                         retryable=response.status in {502, 503, 504})
                data = response.read(MAX_REPLY + 1)
                if len(data) > MAX_REPLY:
                    raise TransportError("Peer response is too large")
                result = json.loads(data)
                if not isinstance(result, dict):
                    raise TransportError("Invalid peer response")
                return result

    def status(self):
        result = self.request("status", {"replica_id": self.profile["local_replica_id"]})
        datasets = result.get("datasets")
        if (type(result.get("protocol")) is not int or result["protocol"] != 1
                or result.get("replica_id") != self.profile["remote_replica_id"]
                or result.get("bound_replica_id") != self.profile["local_replica_id"]
                or not isinstance(datasets, list) or not datasets
                or any(not isinstance(value, str) or value not in SCOPES for value in datasets)
                or len(set(datasets)) != len(datasets)):
            raise TransportError("Peer identity or dataset grant does not match this profile")
        return datasets

    def page(self, dataset, after, version):
        return self.request(dataset + "/pull", {"replica_id": self.profile["local_replica_id"],
                                                "after": after, "snapshot": version})

    def push(self, dataset, bundle):
        return self.request(dataset + "/push", {"replica_id": self.profile["local_replica_id"], "bundle": bundle})


def collect(fetch, sender, dataset):
    after, version, pages, size = "", None, [], 0
    while True:
        if len(pages) >= 4096:
            raise TransportError("Memory export has too many pages")
        frame = fetch(after, version)
        if not isinstance(frame, dict) or set(frame) != {"bundle", "snapshot", "next_cursor"}:
            raise TransportError("Invalid export page")
        bundle = frame["bundle"]
        if (not isinstance(bundle, dict) or set(bundle) != {"protocol", "scope", "replica_id", "records"}
                or type(bundle["protocol"]) is not int or bundle["protocol"] != 1
                or bundle["scope"] != SCOPES[dataset] or bundle["replica_id"] != sender
                or not isinstance(bundle["records"], list) or len(bundle["records"]) > (2 if dataset == "core" else 4)):
            raise TransportError("Export does not match the expected replica and dataset")
        current_version = frame["snapshot"]
        if not isinstance(current_version, str) or not re.fullmatch("[a-f0-9]{64}", current_version):
            raise TransportError("Invalid snapshot version")
        if version is not None and current_version != version:
            raise TransportError("Memory changed during transfer; retry synchronization")
        version = current_version
        size += len(json.dumps(bundle, ensure_ascii=False).encode("utf-8"))
        if size > MAX_COLLECTION:
            raise TransportError("Memory collection exceeds the transfer limit")
        pages.append(bundle)
        cursor = frame["next_cursor"]
        if cursor is None:
            return pages
        if (not isinstance(cursor, str) or not after < cursor or len(cursor) > 512
                or dataset == "core" or not bundle["records"]):
            raise TransportError("Invalid export cursor")
        after = cursor


def synchronize(local, peer, requested=None):
    """Pull, push, then observe accepted remote state; leave conflicts for review."""
    identity = local("GET", "identity")
    profile = peer.profile
    if (not isinstance(identity, dict) or identity.get("replica_id") != profile["local_replica_id"]
            or profile["remote_replica_id"] not in identity.get("peers", [])):
        raise TransportError("Use the bound local account and approve its remote replica first")
    allowed = peer.status()
    selected = list(SCOPES) if requested is None else list(requested)
    if requested is None:
        selected = [value for value in selected if value in allowed]
    if not selected or any(value not in allowed for value in selected) or len(set(selected)) != len(selected):
        raise TransportError("Requested datasets are outside the peer grant")
    report = {}
    for dataset in selected:
        local_route = "import" if dataset == "core" else f"datasets/{dataset}/import"
        local_conflicts = 0
        for packet in collect(lambda after, version: peer.page(dataset, after, version), profile["remote_replica_id"], dataset):
            local_conflicts = local("POST", local_route, packet)["conflicts"]

        def local_page(after, version):
            if dataset == "core":
                packet = local("POST", "export", {})
                return {"bundle": packet, "snapshot": digest(packet), "next_cursor": None}
            return local("POST", f"datasets/{dataset}/export", {"after": after, "snapshot": version})

        outgoing = collect(local_page, profile["local_replica_id"], dataset)
        remote_conflicts = 0
        for packet in outgoing:
            remote_conflicts = peer.push(dataset, packet)["conflicts"]
        for packet in collect(lambda after, version: peer.page(dataset, after, version), profile["remote_replica_id"], dataset):
            local_conflicts = local("POST", local_route, packet)["conflicts"]
        report[dataset] = {"local_conflicts": local_conflicts, "remote_conflicts": remote_conflicts}
    return {"ok": True, "datasets": report}
