from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import self_improvement


def test_explicit_request_is_required():
    with pytest.raises(self_improvement.code_engine.CodingError):
        self_improvement.task_from_request("I can't edit photos yet")


def test_learned_request_submits_after_explicit_authorization(monkeypatch):
    submit = Mock(return_value={"job_id": "j1", "state": "queued", "reply": "started"})
    monkeypatch.setattr(self_improvement.coding_jobs, "submit", submit)
    result = self_improvement.submit("Improve yourself so you can reverse text", activate=True)
    assert result["self_improvement"] is True
    assert result["authorization"] == "explicit_owner_request"
    submit.assert_called_once_with("reverse text", activate=True)


def test_core_request_is_staged_without_activation(monkeypatch):
    submit = Mock(side_effect=AssertionError("core changes must not enter bounded module execution"))
    monkeypatch.setattr(self_improvement.coding_jobs, "submit", submit)
    result = self_improvement.submit("Improve yourself so you can use the camera", activate=True)
    assert result["state"] == "needs_staged_build"
    assert result["active_changed"] is False
    submit.assert_not_called()
