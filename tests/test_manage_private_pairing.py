from io import BytesIO
import json
from unittest.mock import Mock

import pytest

from scripts import manage_private_pairing as manager


@pytest.fixture
def local_config(tmp_path):
    path = tmp_path / "config.json"
    token = "a" * 43
    path.write_text(json.dumps({"mode": "local", "auth_token": token, "server_url": "http://192.0.2.1"}))
    return path, token


def test_issue_uses_only_loopback_and_displays_only_the_grant(local_config, monkeypatch, capsys):
    path, token = local_config
    code = "b" * 32
    response = BytesIO(json.dumps({"code": code, "expires_at": 1}).encode())
    response.status = 201
    factory = Mock()
    connection = factory.return_value
    connection.getresponse.return_value = response
    monkeypatch.setattr(manager, "HTTPConnection", factory)

    assert manager.main(["--config", str(path), "--port", "5001", "issue"]) == 0
    factory.assert_called_once_with("127.0.0.1", 5001, timeout=5)
    connection.request.assert_called_once_with(
        "POST", "/api/pairing/code", headers={"Authorization": "Bearer " + token},
    )
    assert capsys.readouterr().out == f"Pairing code: {code}\nExpires: 1970-01-01 00:00:01 UTC\n"


def test_owner_request_rejects_redirect_without_reading_response_body(local_config, monkeypatch, capsys):
    path, _ = local_config
    response = BytesIO(b"body must not be displayed")
    response.status = 302
    factory = Mock()
    factory.return_value.getresponse.return_value = response
    monkeypatch.setattr(manager, "HTTPConnection", factory)

    with pytest.raises(SystemExit) as exit_info:
        manager.main(["--config", str(path), "list"])
    assert exit_info.value.code == 1
    assert capsys.readouterr().err == "Pairing request failed (HTTP 302). Check the laptop listener.\n"
    assert factory.call_count == 1
    assert factory.return_value.request.call_count == 1


def test_remote_config_is_rejected_before_opening_connection(local_config, monkeypatch, capsys):
    path, token = local_config
    path.write_text(json.dumps({"mode": "remote", "auth_token": token}))
    factory = Mock()
    monkeypatch.setattr(manager, "HTTPConnection", factory)

    with pytest.raises(SystemExit) as exit_info:
        manager.main(["--config", str(path), "list"])
    assert exit_info.value.code == 1
    assert capsys.readouterr().err == "Select the launcher config for the local Sora account.\n"
    factory.assert_not_called()


def test_bind_replica_uses_explicit_identity_and_dataset_scope(local_config, monkeypatch, capsys):
    from uuid import uuid4
    path, token = local_config
    peer = str(uuid4())
    device = "a" * 32
    request = Mock(return_value={"replica_id": peer, "datasets": ["notes"]})
    monkeypatch.setattr(manager, "owner_request", request)
    assert manager.main(["--config", str(path), "bind-replica", device, peer, "--datasets", "notes"]) == 0
    request.assert_called_once_with(5000, token, "PUT", "devices/" + device + "/replica", 200,
                                    {"replica_id": peer, "datasets": ["notes"]})
    assert token not in capsys.readouterr().out


def test_issue_replica_saves_invitation_without_printing_secret(local_config, monkeypatch, tmp_path, capsys):
    import time
    from uuid import uuid4
    path, token = local_config
    peer = str(uuid4())
    output = tmp_path / "invite.json"
    invitation = {"version": 1, "code": "c" * 32, "expires_at": int(time.time()) + 300,
                  "replica_id": peer, "owner_replica_id": str(uuid4()), "datasets": ["notes"]}
    request = Mock(return_value=invitation)
    monkeypatch.setattr(manager, "owner_request", request)
    arguments = ["--config", str(path), "issue-replica", peer, "--datasets", "notes", "--out", str(output)]
    assert manager.main(arguments) == 0
    assert json.loads(output.read_text()) == invitation
    assert output.stat().st_mode & 0o777 == 0o600
    printed = capsys.readouterr().out
    assert invitation["code"] not in printed and token not in printed
    with pytest.raises(SystemExit):
        manager.main(arguments)
    assert request.call_count == 1
