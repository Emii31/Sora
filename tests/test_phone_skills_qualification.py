from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from scripts import qualify_phone_skills as qualifier


@pytest.mark.parametrize('blocked',['daily_apk','existing_app','occupied_backend'])
def test_preflight_refusal_does_not_mutate_phone(monkeypatch,tmp_path,blocked):
    apk,test=Path('app.apk'),Path('test.apk')
    monkeypatch.setattr(qualifier,'apk_identity',lambda _,p: qualifier.TARGET if p==apk else qualifier.TEST)
    if blocked=='daily_apk':monkeypatch.setattr(qualifier,'apk_identity',lambda *_:'com.miru.companion.phoneprobe')
    monkeypatch.setattr(qualifier,'packages',lambda:{qualifier.TARGET} if blocked=='existing_app' else set())
    run=Mock(return_value=SimpleNamespace(returncode=0));monkeypatch.setattr(qualifier.subprocess,'run',run)
    control=Mock(side_effect=AssertionError('Device mutation attempted'));monkeypatch.setattr(qualifier,'adb',control)
    with pytest.raises((ValueError,RuntimeError)):qualifier.qualify(apk,test,Path('aapt'),tmp_path)
    control.assert_not_called()
    assert all('install' not in call.args[0] and 'uninstall' not in call.args[0] for call in run.call_args_list)


def test_locked_phone_refuses_foreground_install(monkeypatch,tmp_path):
    apk,test=Path('app.apk'),Path('test.apk')
    monkeypatch.setattr(qualifier,'apk_identity',lambda _,p:qualifier.TARGET if p==apk else qualifier.TEST)
    monkeypatch.setattr(qualifier,'packages',lambda:set())
    monkeypatch.setattr(qualifier.subprocess,'run',Mock(return_value=SimpleNamespace(returncode=1)))
    control=Mock(return_value='showing=true\ninputRestricted=true');monkeypatch.setattr(qualifier,'adb',control)
    with pytest.raises(RuntimeError,match='Unlock'):qualifier.qualify(apk,test,Path('aapt'),tmp_path)
    assert control.call_count==1 and control.call_args.args==('shell','dumpsys','window','policy')
