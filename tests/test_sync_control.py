from io import BytesIO
from http.client import BadStatusLine
import json
from unittest.mock import Mock
import ssl

import pytest

import replica_transport
from replica_transport import Peer, TransportError
from sync_control import SyncControl, run_sync
from test_replica_transport import connections
from test_replica_transport_api import bind, transport  # noqa: F401
from test_shared_memory_backend import bearer, shared_backend  # noqa: F401


REPORT = {"ok": True, "datasets": {"notes": {"local_conflicts": 0, "remote_conflicts": 0}}}


def test_temporary_disconnect_recovers_with_bounded_waits_and_private_status(tmp_path):
    control = SyncControl(tmp_path / "peer.json")
    operation = Mock(side_effect=[TransportError("private token", retryable=True), REPORT])
    observed = []
    assert run_sync(operation, control, attempts=3, retry_delay=0.5,
                    sleep=lambda delay: observed.append((delay, control.read()))) == REPORT
    assert observed[0][0] == 0.5
    assert observed[0][1]["state"] == "retrying"
    assert observed[0][1]["attempt"] == 1
    assert control.read()["state"] == "succeeded"
    assert control.read()["attempt"] == operation.call_count == 2
    assert control.path.stat().st_mode & 0o777 == 0o600
    assert "private token" not in control.path.read_text()


def test_offline_exhaustion_is_bounded_and_manual_retry_can_recover(tmp_path):
    control = SyncControl(tmp_path / "peer.json")
    operation = Mock(side_effect=TransportError("offline", retryable=True))
    sleep = Mock()
    with pytest.raises(TransportError):
        run_sync(operation, control, attempts=3, sleep=sleep)
    assert operation.call_count == 3 and sleep.call_count == 2
    assert control.read()["state"] == "unavailable"
    assert run_sync(lambda: REPORT, control) == REPORT
    assert control.read()["attempt"] == 1


@pytest.mark.parametrize("error", [TransportError("revoked"), ValueError("bad identity"),
    ssl.SSLCertVerificationError("wrong hostname"), json.JSONDecodeError("malformed", "x", 0)])
def test_permanent_failure_is_never_retried(tmp_path, error):
    control = SyncControl(tmp_path / "peer.json")
    operation, sleep = Mock(side_effect=error), Mock()
    with pytest.raises(type(error)):
        run_sync(operation, control, attempts=5, sleep=sleep)
    assert operation.call_count == 1
    sleep.assert_not_called()
    assert control.read()["state"] == "stopped"


def test_conflicts_need_review_without_retry_or_resolution(tmp_path):
    control = SyncControl(tmp_path / "peer.json")
    report = {"ok": True, "datasets": {"core": {"local_conflicts": 1, "remote_conflicts": 1}}}
    operation = Mock(return_value=report)
    assert run_sync(operation, control, attempts=5) == report
    assert operation.call_count == 1
    assert control.read()["state"] == "needs_review"


def test_invalid_summary_does_not_put_remote_content_in_status(tmp_path):
    control = SyncControl(tmp_path / "peer.json")
    report = {"ok": True, "datasets": {"core": {"local_conflicts": "private memory", "remote_conflicts": 0}}}
    with pytest.raises(ValueError, match="summary"):
        run_sync(lambda: report, control)
    assert "private memory" not in control.path.read_text()
    assert control.read()["state"] == "stopped"


def test_ctrl_c_during_wait_is_recorded_and_releases_lock(tmp_path):
    control = SyncControl(tmp_path / "peer.json")
    with pytest.raises(KeyboardInterrupt):
        run_sync(Mock(side_effect=TransportError("offline", retryable=True)), control,
                 attempts=2, sleep=Mock(side_effect=KeyboardInterrupt))
    assert control.read()["state"] == "cancelled"
    assert run_sync(lambda: REPORT, control) == REPORT


def test_second_run_cannot_overlap_or_replace_active_status(tmp_path):
    control = SyncControl(tmp_path / "peer.json")
    operation = Mock(return_value=REPORT)
    with control.locked():
        with pytest.raises(ValueError, match="Another sync"):
            run_sync(operation, SyncControl(control.profile))
    operation.assert_not_called()
    assert not control.path.exists()


@pytest.mark.parametrize("attempts,delay", [(0, 2), (6, 2), (True, 2), (1, -1), (1, 11), (1, float("nan")), (1, float("inf"))])
def test_invalid_retry_limits_do_not_start(tmp_path, attempts, delay):
    operation = Mock()
    with pytest.raises(ValueError):
        run_sync(operation, SyncControl(tmp_path / "peer.json"), attempts=attempts, retry_delay=delay)
    operation.assert_not_called()


@pytest.mark.parametrize("kind", ["status-link", "lock-link", "public-status"])
def test_unsafe_control_files_are_rejected_without_overwriting(tmp_path, kind):
    control = SyncControl(tmp_path / "peer.json")
    sentinel = tmp_path / "sentinel"
    sentinel.write_text("keep this")
    if kind == "status-link":
        control.path.symlink_to(sentinel)
    elif kind == "lock-link":
        control.lock_path.symlink_to(sentinel)
    else:
        control.path.write_text("keep this")
        control.path.chmod(0o644)
    with pytest.raises((ValueError, OSError)):
        run_sync(lambda: REPORT, control)
    assert sentinel.read_text() == "keep this"
    if kind == "public-status":
        assert control.path.read_text() == "keep this"


@pytest.mark.parametrize("status,retryable", [(302, False), (401, False), (403, False), (409, False),
                                             (429, False), (500, False), (502, True), (503, True), (504, True)])
def test_real_peer_http_status_classification(monkeypatch, status, retryable):
    peer = Peer.__new__(Peer)
    peer.host, peer.port, peer.context, peer.profile = "127.0.0.1", 5443, object(), {"token": "secret"}
    response = BytesIO(b"private remote error")
    response.status = status
    factory = Mock()
    factory.return_value.getresponse.return_value = response
    monkeypatch.setattr(replica_transport, "HTTPSConnection", factory)
    with pytest.raises(TransportError) as raised:
        peer.request("status", {})
    assert raised.value.retryable is retryable
    assert "private" not in str(raised.value)


def test_peer_network_failure_is_retryable_but_certificate_error_is_not(monkeypatch):
    peer = Peer.__new__(Peer)
    peer.host, peer.port, peer.context, peer.profile = "127.0.0.1", 5443, object(), {"token": "secret"}
    factory = Mock()
    monkeypatch.setattr(replica_transport, "HTTPSConnection", factory)
    factory.return_value.request.side_effect = ConnectionRefusedError("private connection detail")
    with pytest.raises(TransportError) as error:
        peer.request("status", {})
    assert error.value.retryable
    factory.return_value.request.side_effect = ssl.SSLCertVerificationError("untrusted")
    with pytest.raises(ssl.SSLCertVerificationError):
        peer.request("status", {})
    factory.return_value.request.side_effect = BadStatusLine("malformed response")
    with pytest.raises(BadStatusLine):
        peer.request("status", {})


def test_lost_push_response_retries_without_duplicate_notes_or_lost_edits(transport, tmp_path):
    from replica_transport import synchronize
    owner, wifi, account, phone, a, b, paired = transport
    assert bind(transport, ["notes"]).status_code == 200
    for identity, title in ((account, "Laptop note"), (phone, "Phone note")):
        assert owner.post("/api/notes", headers=bearer(identity), json={"title": title, "content": title}).status_code == 201
    local, peer = connections(transport)
    push = peer.push
    lost = False

    def push_then_disconnect(dataset, packet):
        nonlocal lost
        reply = push(dataset, packet)
        if not lost:
            lost = True
            raise TransportError("Response lost after accepted write", retryable=True)
        return reply

    peer.push = push_then_disconnect
    control = SyncControl(tmp_path / "peer.json")
    result = run_sync(lambda: synchronize(local, peer, ["notes"]), control, attempts=2, sleep=lambda _: None)
    assert result["datasets"]["notes"] == {"local_conflicts": 0, "remote_conflicts": 0}
    assert control.read()["attempt"] == 2
    for identity in (account, phone):
        notes = owner.get("/api/notes", headers=bearer(identity)).json["notes"]
        assert sorted(note["title"] for note in notes) == ["Laptop note", "Phone note"]


def test_grant_rechecked_after_disconnect_and_revocation(transport, tmp_path):
    from replica_transport import synchronize
    owner, wifi, account, phone, a, b, paired = transport
    assert bind(transport, ["notes"]).status_code == 200
    local, peer = connections(transport)
    disconnected = False

    def reconnect():
        nonlocal disconnected
        if not disconnected:
            disconnected = True
            raise TransportError("offline", retryable=True)
        return synchronize(local, peer, ["notes"])

    def revoke(_):
        assert owner.delete("/api/pairing/devices/" + paired["device_id"], headers=bearer(account)).status_code == 204

    control = SyncControl(tmp_path / "peer.json")
    with pytest.raises(TransportError):
        run_sync(reconnect, control, attempts=5, sleep=revoke)
    assert control.read()["state"] == "stopped"
    assert control.read()["attempt"] == 2
