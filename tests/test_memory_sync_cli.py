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


def test_dataset_cli_collects_all_pages_and_replays_them(tmp_path, monkeypatch):
    config = tmp_path / "config.json"
    config.write_text(json.dumps({"mode": "local", "auth_token": "t" * 43}))
    output = tmp_path / "notes.json"
    calls = []

    def request(port, token, method, route, payload=None):
        calls.append((route, payload))
        if route.endswith("import"):
            return {"conflicts": 0}
        if not payload["after"]:
            return {"bundle": {"page": 1}, "snapshot": "snapshot-1", "next_cursor": "key-1"}
        assert payload["snapshot"] == "snapshot-1"
        return {"bundle": {"page": 2}, "snapshot": "snapshot-1", "next_cursor": None}

    monkeypatch.setattr(memory_sync, "local_request", request)
    base = ["--config", str(config), "--dataset", "notes"]
    assert memory_sync.main([*base, "export", "--out", str(output)]) == 0
    package = json.loads(output.read_text())
    assert package["dataset"] == "notes" and len(package["bundles"]) == 2
    assert memory_sync.main([*base, "import", "--file", str(output)]) == 0
    assert calls[-2:] == [("datasets/notes/import", {"page": 1}), ("datasets/notes/import", {"page": 2})]


def test_failed_later_export_page_leaves_no_output_file(tmp_path, monkeypatch):
    config = tmp_path / "config.json"
    config.write_text(json.dumps({"mode": "local", "auth_token": "t" * 43}))
    output = tmp_path / "archive.json"

    def request(port, token, method, route, payload):
        if payload["after"]:
            raise ValueError("Memory changed during export")
        return {"bundle": {}, "snapshot": "snapshot-1", "next_cursor": "next"}

    monkeypatch.setattr(memory_sync, "local_request", request)
    with pytest.raises(SystemExit) as error:
        memory_sync.main(["--config", str(config), "--dataset", "archive", "export", "--out", str(output)])
    assert error.value.code == 1
    assert not output.exists()
