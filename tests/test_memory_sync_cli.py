import json
import stat

import pytest

from scripts import memory_sync


def test_private_output_is_complete_and_never_overwrites(tmp_path):
    output = tmp_path / "memories.json"
    payload = {"synthetic": "Local-only fact"}
    memory_sync.write_private(output, payload)
    assert json.loads(output.read_text()) == payload
    assert stat.S_IMODE(output.stat().st_mode) == 0o600
    with pytest.raises(FileExistsError):
        memory_sync.write_private(output, {"replacement": True})
    assert json.loads(output.read_text()) == payload
    assert list(tmp_path.glob(".sora-sync-*")) == []


def test_invalid_and_oversized_files_rejected(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("[]")
    with pytest.raises(ValueError):
        memory_sync.read_bundle(path)
    path.write_bytes(b"x" * (memory_sync.MAX_BUNDLE + 1))
    with pytest.raises(ValueError):
        memory_sync.read_bundle(path)


def test_cli_reads_credential_from_config_and_exports_without_printing_memory(tmp_path, monkeypatch, capsys):
    token = "t" * 43
    config = tmp_path / "config.json"
    config.write_text(json.dumps({"mode": "local", "auth_token": token}))
    output = tmp_path / "export.json"
    received = []

    def request(port, credential, method, route, payload):
        received.append((port, credential, method, route, payload))
        return {"records": [{"content": "Synthetic private memory"}]}

    monkeypatch.setattr(memory_sync, "local_request", request)
    assert memory_sync.main(["--config", str(config), "--port", "5010", "export", "--out", str(output)]) == 0
    assert received == [(5010, token, "POST", "export", {})]
    printed = capsys.readouterr().out
    assert token not in printed and "Synthetic private memory" not in printed
    assert json.loads(output.read_text())["records"][0]["content"] == "Synthetic private memory"
