from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest
from scripts import qualify_phone_voice_tasks as qualifier


@pytest.mark.parametrize('blocked', ['approved_apk', 'existing_test_app', 'occupied_port'])
def test_refusal_never_installs_stops_or_removes_any_app(monkeypatch, tmp_path, blocked):
    apk, test = Path('app.apk'), Path('test.apk')
    identity = lambda tool, p: qualifier.TARGET if p == apk else qualifier.TEST
    if blocked == 'approved_apk':
        identity = lambda *_: 'com.miru.companion.phoneprobe'
    monkeypatch.setattr(qualifier, 'apk_identity', identity)
    monkeypatch.setattr(qualifier, 'packages', lambda: {qualifier.TARGET} if blocked == 'existing_test_app' else set())
    run = Mock(return_value=SimpleNamespace(returncode=0))
    monkeypatch.setattr(qualifier.subprocess, 'run', run)
    control = Mock(side_effect=AssertionError('Unexpected device mutation'))
    monkeypatch.setattr(qualifier, 'adb', control)
    with pytest.raises((RuntimeError, ValueError)):
        qualifier.qualify(apk, test, Path('aapt'), tmp_path)
    control.assert_not_called()
    assert all('install' not in call.args[0] and 'uninstall' not in call.args[0] for call in run.call_args_list)
