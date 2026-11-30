import json
from pathlib import Path
import subprocess
import time
from unittest.mock import Mock
from uuid import uuid4

import pytest

import replica_enrollment as enrollment


@pytest.fixture(scope="module")
def ca(tmp_path_factory):
    root = tmp_path_factory.mktemp("enrollment-ca")
    pem = root / "ca.pem"
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
        "-subj", "/CN=Sora test CA", "-keyout", str(root / "ca.key"), "-out", str(pem),
        "-addext", "basicConstraints=critical,CA:TRUE"], check=True, capture_output=True, timeout=20)
    return pem, enrollment.certificate_data(pem)[1]


@pytest.fixture
def prepared(tmp_path, monkeypatch, ca):
    local_id, remote_id = str(uuid4()), str(uuid4())
    identity = {"replica_id": local_id, "peers": []}

    def local(method, route, payload=None):
        if method == "GET":
            return identity
        assert route == "peers" and payload == {"replica_id": remote_id}
        if remote_id not in identity["peers"]:
            identity["peers"].append(remote_id)
        return {"ok": True}

    invite = {"version": 1, "code": "x" * 32, "expires_at": int(time.time()) + 300,
              "replica_id": local_id, "owner_replica_id": remote_id, "datasets": ["core", "notes"]}
    invite_path = tmp_path / "invite.json"
    invite_path.write_text(json.dumps(invite))
    invite_path.chmod(0o600)
    output = tmp_path / "profile.json"
    response = {"replica_id": local_id, "owner_replica_id": remote_id,
                "datasets": invite["datasets"], "token": "sora-phone-" + "t" * 43}
    redeem = Mock(return_value=response)
    peer = Mock()
    peer.return_value.status.return_value = invite["datasets"]
    monkeypatch.setattr(enrollment, "redeem", redeem)
    monkeypatch.setattr(enrollment, "Peer", peer)
    arguments = (local, invite_path, "https://192.168.1.2:5443", ca[0], ca[1], output)
    return arguments, identity, redeem, peer, output


def test_enrollment_publishes_private_profile_and_approves_peer(prepared):
    arguments, identity, redeem, peer, output = prepared
    assert enrollment.enroll(*arguments) == {"ok": True, "datasets": ["core", "notes"]}
    profile = json.loads(output.read_text())
    assert profile["local_replica_id"] == identity["replica_id"]
    assert profile["remote_replica_id"] in identity["peers"]
    assert output.stat().st_mode & 0o777 == 0o600
    assert Path(str(output) + ".ca.pem").stat().st_mode & 0o777 == 0o600
    assert not Path(str(output) + ".pending").exists()
    assert redeem.call_count == 1


def test_fingerprint_mismatch_does_not_redeem_or_write_profile(prepared):
    arguments, identity, redeem, peer, output = prepared
    modified = (*arguments[:4], "0" * 64, output)
    with pytest.raises(enrollment.EnrollmentError, match="fingerprint"):
        enrollment.enroll(*modified)
    redeem.assert_not_called()
    assert not output.exists() and identity["peers"] == []


def test_wrong_account_or_expired_invitation_does_not_redeem(prepared):
    arguments, identity, redeem, peer, output = prepared
    original_id = identity["replica_id"]
    identity["replica_id"] = str(uuid4())
    with pytest.raises(enrollment.EnrollmentError, match="local account"):
        enrollment.enroll(*arguments)
    identity["replica_id"] = original_id
    value = json.loads(arguments[1].read_text())
    value["expires_at"] = 0
    arguments[1].write_text(json.dumps(value))
    with pytest.raises(enrollment.EnrollmentError, match="expired"):
        enrollment.enroll(*arguments)
    redeem.assert_not_called()


def test_existing_profile_is_preserved_without_redeeming(prepared):
    arguments, identity, redeem, peer, output = prepared
    output.write_text("Existing credential must remain")
    with pytest.raises(enrollment.EnrollmentError, match="already exists"):
        enrollment.enroll(*arguments)
    assert output.read_text() == "Existing credential must remain"
    redeem.assert_not_called()


def test_resume_keeps_credential_and_does_not_redeem_again(prepared):
    arguments, identity, redeem, peer, output = prepared
    peer.return_value.status.side_effect = OSError("peer offline after redemption")
    with pytest.raises(OSError):
        enrollment.enroll(*arguments)
    before = output.read_bytes()
    pending = Path(str(output) + ".pending")
    assert pending.exists() and pending.stat().st_mode & 0o777 == 0o600
    assert identity["peers"] == []
    peer.return_value.status.side_effect = None
    assert enrollment.resume(arguments[0], output)["ok"]
    assert redeem.call_count == 1 and output.read_bytes() == before
    assert not pending.exists()


def test_resume_recovers_interrupted_file_publication(prepared, monkeypatch):
    arguments, identity, redeem, peer, output = prepared
    original = enrollment.atomic_private
    counter = 0

    def fail_second(path, data):
        nonlocal counter
        counter += 1
        if counter == 2:
            raise OSError("interrupted before CA publication")
        original(path, data)

    monkeypatch.setattr(enrollment, "atomic_private", fail_second)
    with pytest.raises(OSError):
        enrollment.enroll(*arguments)
    assert not output.exists() and Path(str(output) + ".pending").exists()
    monkeypatch.setattr(enrollment, "atomic_private", original)
    assert enrollment.resume(arguments[0], output)["ok"]
    assert redeem.call_count == 1


def test_changed_managed_ca_is_not_overwritten_on_resume(prepared):
    arguments, identity, redeem, peer, output = prepared
    peer.return_value.status.side_effect = OSError("offline")
    with pytest.raises(OSError):
        enrollment.enroll(*arguments)
    ca_path = Path(str(output) + ".ca.pem")
    ca_path.write_text("Changed certificate")
    peer.return_value.status.side_effect = None
    with pytest.raises(enrollment.EnrollmentError, match="CA differs"):
        enrollment.resume(arguments[0], output)
    assert ca_path.read_text() == "Changed certificate"


def test_profile_output_is_locked_against_concurrent_enrollment(tmp_path):
    output = tmp_path / "profile.json"
    with enrollment.output_lock(output):
        with pytest.raises(enrollment.EnrollmentError, match="Another enrollment"):
            with enrollment.output_lock(output):
                pytest.fail("concurrent enrollment acquired the same output")


def test_multiple_certificate_bundle_is_rejected_before_redemption(prepared, ca, tmp_path):
    arguments, identity, redeem, peer, output = prepared
    chain = tmp_path / "chain.pem"
    chain.write_text(ca[0].read_text() * 2)
    modified = (*arguments[:3], chain, *arguments[4:])
    with pytest.raises(enrollment.EnrollmentError, match="exactly one"):
        enrollment.enroll(*modified)
    redeem.assert_not_called()


def test_modified_profile_is_not_overwritten_by_resume(prepared):
    arguments, identity, redeem, peer, output = prepared
    peer.return_value.status.side_effect = OSError("offline")
    with pytest.raises(OSError):
        enrollment.enroll(*arguments)
    profile = json.loads(output.read_text())
    profile["token"] = "sora-phone-" + "q" * 43
    output.write_text(json.dumps(profile))
    changed = output.read_bytes()
    with pytest.raises(enrollment.EnrollmentError, match="Existing profile differs"):
        enrollment.resume(arguments[0], output)
    assert output.read_bytes() == changed
