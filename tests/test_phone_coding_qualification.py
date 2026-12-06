from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from scripts import qualify_phone_coding as qualifier


@pytest.mark.parametrize('present', [True, False])
def test_daily_snapshot_preserves_presence_without_reinstalling(monkeypatch, present):
    monkeypatch.setattr(qualifier, 'packages', lambda: {qualifier.VOICE} if present else set())
    fingerprint = Mock(return_value='a' * 64)
    monkeypatch.setattr(qualifier, 'voice_fingerprint', fingerprint)
    assert qualifier.daily_snapshot() == ('a' * 64 if present else None)
    assert fingerprint.call_count == int(present)


@pytest.mark.parametrize('blocked', ['daily_app', 'existing_test_app', 'busy_port'])
def test_coding_qualification_refuses_before_any_device_mutation(monkeypatch, tmp_path, blocked):
    apk, test = Path('app.apk'), Path('test.apk')
    monkeypatch.setattr(qualifier, 'apk_identity', lambda _, p: (
        'com.miru.companion.phoneprobe' if blocked == 'daily_app' else qualifier.TARGET if p == apk else qualifier.TEST))
    monkeypatch.setattr(qualifier, 'packages', lambda: {qualifier.TARGET} if blocked == 'existing_test_app' else set())
    run = Mock(return_value=SimpleNamespace(returncode=0))
    monkeypatch.setattr(qualifier.subprocess, 'run', run)
    mutate = Mock(side_effect=AssertionError('Unexpected device mutation'))
    monkeypatch.setattr(qualifier, 'adb', mutate)
    with pytest.raises((ValueError, RuntimeError)):
        qualifier.qualify(apk, test, Path('model.gguf'), Path('aapt'), tmp_path)
    mutate.assert_not_called()
    assert all('install' not in call.args[0] and 'uninstall' not in call.args[0] for call in run.call_args_list)
