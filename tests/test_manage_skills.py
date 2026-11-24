from io import BytesIO, StringIO
import json
import sys
from unittest.mock import Mock

import pytest

from scripts import manage_skills

DIGEST = "a" * 64


@pytest.fixture
def local_config(tmp_path):
    path = tmp_path / "config.json"
    token = "b" * 43
    path.write_text(json.dumps({"mode": "local", "auth_token": token, "server_url": "https://example.invalid"}))
    return ["--config", str(path), "--port", "5001"], token


def test_approval_requires_explicit_confirmation_and_uses_reviewed_digest(local_config, monkeypatch, capsys):
    args, token = local_config
    response = BytesIO(b'{"status":"approved"}')
    response.status = 200
    factory = Mock()
    factory.return_value.getresponse.return_value = response
    monkeypatch.setattr(manage_skills, "HTTPConnection", factory)
    approve = args + ["approve", "packing", "2", DIGEST]
    with pytest.raises(SystemExit) as failure:
        manage_skills.main(approve)
    assert failure.value.code == 2
    factory.assert_not_called()
    capsys.readouterr()

    assert manage_skills.main(approve + ["--confirm"]) == 0
    factory.assert_called_once_with("127.0.0.1", 5001, timeout=5)
    request = factory.return_value.request.call_args
    assert request.args == ("POST", "/api/skill-proposals/packing/2/approve")
    assert request.kwargs["headers"]["Authorization"] == "Bearer " + token
    assert json.loads(request.kwargs["body"]) == {"digest": DIGEST, "confirm": True}
    assert json.loads(capsys.readouterr().out) == {"status": "approved"}


def test_run_reads_from_stdin_and_prints_only_markdown(local_config, monkeypatch, capsys):
    args, token = local_config
    text = "Tea\nচা\n"
    monkeypatch.setattr(sys, "stdin", StringIO(text))
    markdown = "- [ ] Tea\n- [ ] চা\n"
    request = Mock(return_value={"markdown": markdown})
    monkeypatch.setattr(manage_skills, "_request", request)
    assert manage_skills.main(args + ["run", "packing", "1", DIGEST]) == 0
    request.assert_called_once_with(5001, token, "POST", "/packing/1/run", {"digest": DIGEST, "text": text})
    assert capsys.readouterr().out == markdown


def test_redirect_is_rejected_without_repeating_the_request(local_config, monkeypatch, capsys):
    args, token = local_config
    response = BytesIO(token.encode())
    response.status = 302
    factory = Mock()
    factory.return_value.getresponse.return_value = response
    monkeypatch.setattr(manage_skills, "HTTPConnection", factory)
    with pytest.raises(SystemExit) as failure:
        manage_skills.main(args + ["list"])
    assert failure.value.code == 1
    assert factory.return_value.request.call_count == 1
    stdout, stderr = capsys.readouterr()
    assert not stdout and "HTTP 302" in stderr and token not in stderr


def test_preview_reads_exact_version_without_request_input(local_config, monkeypatch, capsys):
    args, token = local_config
    preview = {"digest": DIGEST, "status": "pending", "synthetic": True}
    request = Mock(return_value=preview)
    monkeypatch.setattr(manage_skills, "_request", request)
    assert manage_skills.main(args + ["preview", "packing", "2"]) == 0
    request.assert_called_once_with(5001, token, "GET", "/packing/2/preview", None)
    assert json.loads(capsys.readouterr().out) == preview
