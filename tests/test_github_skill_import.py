import pytest
from hashlib import sha256

import github_skill_import


MANIFEST = {
    "schema_version": 1,
    "skill_id": "photo-checklist",
    "name": "Photo checklist",
    "description": "Prepare a checklist for photo edits.",
    "capability": "text.checklist",
    "settings": {"heading": "Photo steps"},
}


def test_locator_allows_only_raw_github_manifest_paths():
    assert github_skill_import.manifest_url("owner/repo", "main", "sora-skill.json") == (
        "https://raw.githubusercontent.com/owner/repo/main/sora-skill.json"
    )
    with pytest.raises(github_skill_import.GitHubImportError):
        github_skill_import.manifest_url("owner/repo", "main", "../skill.json")
    with pytest.raises(github_skill_import.GitHubImportError):
        github_skill_import.manifest_url("owner/repo", "main", "skill.yaml")


def test_import_saves_pending_proposal_without_execution(monkeypatch):
    content = b'{"schema_version": 1}'
    monkeypatch.setattr(github_skill_import, "_read_manifest", lambda url: (MANIFEST, content))
    monkeypatch.setattr(github_skill_import.skill_agent, "owner_directory", lambda: "/tmp/owner")
    saved = []
    monkeypatch.setattr(
        github_skill_import.skill_proposals,
        "submit_proposal",
        lambda directory, body: (saved.append((directory, body)) or ({"status": "pending"}, True)),
    )
    result = github_skill_import.import_manifest("owner/repo", "main", "sora-skill.json", sha256(content).hexdigest())
    assert result["created"] is True
    assert result["approval_changed"] is False
    assert result["execution_performed"] is False
    assert result["source_sha256"] == sha256(content).hexdigest()
    assert saved == [("/tmp/owner", MANIFEST)]


def test_import_rejects_non_declarative_manifest(monkeypatch):
    content = b'{"run": "python setup.py"}'
    monkeypatch.setattr(github_skill_import, "_read_manifest", lambda url: ({"run": "python setup.py"}, content))
    with pytest.raises(github_skill_import.GitHubImportError, match="exactly"):
        github_skill_import.import_manifest("owner/repo", "main", "sora-skill.json", sha256(content).hexdigest())


def test_import_rejects_digest_mismatch(monkeypatch):
    content = b'{}'
    monkeypatch.setattr(github_skill_import, "_read_manifest", lambda url: (MANIFEST, content))
    with pytest.raises(github_skill_import.GitHubImportError, match="digest mismatch"):
        github_skill_import.import_manifest("owner/repo", "main", "sora-skill.json", "0" * 64)
