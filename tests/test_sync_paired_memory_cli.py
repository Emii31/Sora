import json
from unittest.mock import Mock

import pytest

from scripts import sync_paired_memory as cli


def test_cli_success_outputs_only_summary(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "owner_token", lambda path: "private-local-token")
    monkeypatch.setattr(cli, "read_profile", lambda path: {"token": "private-pairing-token"})
    monkeypatch.setattr(cli, "Peer", lambda profile: object())
    synchronize = Mock(return_value={"ok": True, "datasets": {"notes": {"local_conflicts": 0, "remote_conflicts": 0}}})
    monkeypatch.setattr(cli, "synchronize", synchronize)
    assert cli.main(["--config", str(tmp_path / "owner.json"), "--peer", str(tmp_path / "peer.json"), "--datasets", "notes"]) == 0
    output = capsys.readouterr().out
    assert "private-" not in output
    assert json.loads(output)["ok"] is True
    assert synchronize.call_args.args[2] == ["notes"]


def test_cli_failure_does_not_echo_credentials_or_private_errors(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "owner_token", lambda path: "private-local-token")
    monkeypatch.setattr(cli, "read_profile", Mock(side_effect=ValueError("private-pairing-token in an invalid profile")))
    with pytest.raises(SystemExit) as error:
        cli.main(["--config", str(tmp_path / "owner.json"), "--peer", str(tmp_path / "peer.json")])
    assert error.value.code == 1
    output = capsys.readouterr().err
    assert "private-local-token" not in output and "private-pairing-token" not in output


def test_status_is_read_without_credentials_or_network(tmp_path, monkeypatch, capsys):
    control = cli.SyncControl(tmp_path / "peer.json")
    control.write({"version": 1, "state": "unavailable", "attempt": 2})
    token = Mock(side_effect=AssertionError("No account access during status read"))
    monkeypatch.setattr(cli, "owner_token", token)
    assert cli.main(["--peer", str(tmp_path / "peer.json"), "--show-status"]) == 0
    assert json.loads(capsys.readouterr().out)["state"] == "unavailable"
    token.assert_not_called()


def test_cli_cancel_exits_130_and_records_cancellation(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "owner_token", lambda path: "private-token")
    monkeypatch.setattr(cli, "read_profile", lambda path: {})
    monkeypatch.setattr(cli, "Peer", lambda profile: object())
    monkeypatch.setattr(cli, "synchronize", Mock(side_effect=KeyboardInterrupt))
    with pytest.raises(SystemExit) as error:
        cli.main(["--config", str(tmp_path / "owner.json"), "--peer", str(tmp_path / "peer.json")])
    assert error.value.code == 130
    assert cli.SyncControl(tmp_path / "peer.json").read()["state"] == "cancelled"
    assert "private-token" not in capsys.readouterr().err
