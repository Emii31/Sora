from io import BytesIO
import json
from unittest.mock import Mock
from uuid import uuid4

import pytest

from replica_transport import Peer, TransportError, collect, private_origin, read_profile, synchronize
from memory_replica import digest
from test_replica_transport_api import PREFIX, SECURE, bind, transport  # noqa: F401
from test_shared_memory_backend import bearer, shared_backend  # noqa: F401


@pytest.fixture
def profile_file(tmp_path):
    path = tmp_path / "peer.json"
    profile = {"version": 1, "origin": "https://192.168.1.2:5443", "token": "sora-phone-" + "a" * 43,
               "local_replica_id": str(uuid4()), "remote_replica_id": str(uuid4()), "ca_file": "ca.pem"}
    path.write_text(json.dumps(profile))
    path.chmod(0o600)
    return path, profile


def test_profile_has_private_mode_and_explicit_scoped_credentials(profile_file):
    path, profile = profile_file
    assert read_profile(path)["ca_file"] == str(path.parent / "ca.pem")
    path.chmod(0o644)
    with pytest.raises(TransportError, match="owner-only"):
        read_profile(path)
    path.chmod(0o600)
    profile["token"] = "a" * 43
    path.write_text(json.dumps(profile))
    with pytest.raises(TransportError, match="scoped"):
        read_profile(path)


@pytest.mark.parametrize("origin", ["http://192.168.1.2:5443", "https://8.8.8.8", "https://169.254.169.254",
    "https://100.64.0.1", "https://example.com", "https://user:pass@192.168.1.2", "https://192.168.1.2/path",
    "https://192.168.1.2?token=x", "https://192.168.1.2/#x", "https://127.0.0.1:0"])
def test_unsafe_or_nonprivate_origins_rejected(origin):
    with pytest.raises(TransportError):
        private_origin(origin)


def test_private_origin_preserves_address_and_port():
    assert private_origin("https://192.168.1.2:5443") == ("192.168.1.2", 5443)
    assert private_origin("https://127.0.0.1:5443") == ("127.0.0.1", 5443)


def test_peer_does_not_follow_redirect_or_print_response_body(monkeypatch):
    import replica_transport
    peer = Peer.__new__(Peer)
    peer.host, peer.port, peer.context = "192.168.1.2", 5443, object()
    peer.profile = {"token": "sora-phone-" + "a" * 43}
    response = BytesIO(b"private error response must not be displayed")
    response.status = 302
    factory = Mock()
    factory.return_value.getresponse.return_value = response
    monkeypatch.setattr(replica_transport, "HTTPSConnection", factory)
    with pytest.raises(TransportError) as error:
        peer.request("status", {})
    assert "private error" not in str(error.value)
    assert factory.call_count == 1
    factory.assert_called_once_with("192.168.1.2", 5443, context=peer.context, timeout=15)


def connections(values):
    owner, wifi, account, phone, a, b, paired = values
    peer = Peer.__new__(Peer)
    peer.profile = {"local_replica_id": b, "remote_replica_id": a}

    def remote(route, payload):
        response = wifi.post(PREFIX + "/" + route, headers=bearer(paired), json=payload, **SECURE)
        if response.status_code != 200:
            raise TransportError("Rejected transport operation")
        return response.json

    def local(method, route, payload=None):
        response = owner.open("/api/memory-sync/" + route, method=method, headers=bearer(phone), json=payload)
        if response.status_code != 200:
            raise TransportError("Rejected local operation")
        return response.json

    peer.request = remote
    return local, peer


def test_sync_roundtrip_merges_both_independent_accounts(transport):
    owner, wifi, account, phone, a, b, paired = transport
    assert bind(transport).status_code == 200
    owner.patch("/api/core-memory/human", headers=bearer(phone), json={"content": "A phone-local preference", "expected_revision": 0})
    for identity, text in ((account, "Laptop note"), (phone, "Phone note")):
        assert owner.post("/api/notes", headers=bearer(identity), json={"title": text, "content": text}).status_code == 201
    local, peer = connections(transport)
    report = synchronize(local, peer)
    assert set(report["datasets"]) == {"core", "notes", "archive", "journals"}
    for counts in report["datasets"].values():
        assert counts == {"local_conflicts": 0, "remote_conflicts": 0}
    assert owner.get("/api/core-memory", headers=bearer(account)).json["blocks"]["human"]["content"] == "A phone-local preference"
    for identity in (account, phone):
        assert len(owner.get("/api/notes", headers=bearer(identity)).json["notes"]) == 2
    assert synchronize(local, peer) == report


def test_conflicts_are_reported_instead_of_silently_resolved(transport):
    owner, wifi, account, phone, a, b, paired = transport
    assert bind(transport).status_code == 200
    for identity, text in ((account, "Laptop fact"), (phone, "Phone fact")):
        owner.patch("/api/core-memory/human", headers=bearer(identity), json={"content": text, "expected_revision": 0})
    local, peer = connections(transport)
    report = synchronize(local, peer, ["core"])
    assert report["datasets"]["core"] == {"local_conflicts": 1, "remote_conflicts": 1}
    assert owner.get("/api/core-memory", headers=bearer(phone)).json["blocks"]["human"]["content"] == "Phone fact"


def test_wrong_local_identity_stops_before_peer_contact(transport):
    assert bind(transport).status_code == 200
    local, peer = connections(transport)
    peer.profile["local_replica_id"] = str(uuid4())
    peer.request = Mock(side_effect=AssertionError("must not contact peer"))
    with pytest.raises(TransportError, match="bound local account"):
        synchronize(local, peer)
    peer.request.assert_not_called()


def test_snapshot_change_is_rejected_before_returning_a_collection():
    sender = str(uuid4())
    versions = [digest("first"), digest("changed")]

    def fetch(after, version):
        return {"bundle": {"protocol": 1, "scope": "personal-notes", "replica_id": sender, "records": [{"key": "test"}]},
                "snapshot": versions[bool(after)], "next_cursor": "next" if not after else None}

    with pytest.raises(TransportError, match="changed"):
        collect(fetch, sender, "notes")
