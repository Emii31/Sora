import json
from unittest.mock import Mock

import pytest

from scripts import enroll_paired_memory as cli


def test_cli_enroll_passes_paths_and_prints_only_summary(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "owner_token", lambda path: "private-local-credential")
    enrolled = Mock(return_value={"ok": True, "datasets": ["notes"]})
    monkeypatch.setattr(cli, "enroll", enrolled)
    assert cli.main(["--config", str(tmp_path / "owner.json"), "enroll", "--invite", str(tmp_path / "invite.json"),
                     "--origin", "https://192.168.1.2:5443", "--ca-file", str(tmp_path / "ca.pem"),
                     "--ca-sha256", "a" * 64, "--out", str(tmp_path / "peer.json")]) == 0
    printed = capsys.readouterr().out
    assert json.loads(printed) == {"ok": True, "datasets": ["notes"]}
    assert "private-local-credential" not in printed
    assert enrolled.call_args.args[1] == tmp_path / "invite.json"


def test_cli_resume_redacts_private_failure(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "owner_token", lambda path: "private-local-credential")
    monkeypatch.setattr(cli, "resume", Mock(side_effect=ValueError("private-pairing-token and code")))
    with pytest.raises(SystemExit) as error:
        cli.main(["--config", str(tmp_path / "owner.json"), "resume", "--profile", str(tmp_path / "peer.json")])
    assert error.value.code == 1
    output = capsys.readouterr().err
    assert "private-pairing-token" not in output and "private-local-credential" not in output
