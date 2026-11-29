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
