from pathlib import Path
from unittest.mock import Mock
import pytest
from scripts import qualify_android_phone_actions as qualifier


@pytest.mark.parametrize('existing',[qualifier.TARGET,qualifier.TEST])
def test_existing_phone_app_is_preserved(tmp_path,monkeypatch,existing):
    monkeypatch.setattr(qualifier,'apk_identity',lambda _,path: qualifier.TARGET if path.name=='app.apk' else qualifier.TEST)
    monkeypatch.setattr(qualifier,'packages',lambda:{existing})
    mutate=Mock(side_effect=AssertionError('Existing app must not be touched'))
    monkeypatch.setattr(qualifier,'adb',mutate)
    with pytest.raises(RuntimeError,match='Refusing to replace'):
        qualifier.qualify(Path('app.apk'),Path('test.apk'),Path('aapt'),tmp_path)
    mutate.assert_not_called()


def test_wrong_apk_identity_stops_before_device_access(tmp_path,monkeypatch):
    monkeypatch.setattr(qualifier,'apk_identity',lambda *_:'com.miru.companion.phoneprobe')
    mutate=Mock(side_effect=AssertionError('Wrong APK must not be installed'))
    monkeypatch.setattr(qualifier,'adb',mutate)
    with pytest.raises(RuntimeError,match='standard disposable'):
        qualifier.qualify(Path('app.apk'),Path('test.apk'),Path('aapt'),tmp_path)
    mutate.assert_not_called()


def test_occupied_phone_backend_is_never_interrupted(tmp_path,monkeypatch):
    monkeypatch.setattr(qualifier,'apk_identity',lambda _,path: qualifier.TARGET if path.name=='app.apk' else qualifier.TEST)
    monkeypatch.setattr(qualifier,'packages',lambda:set())
    monkeypatch.setattr(qualifier,'voice_fingerprint',lambda:'a'*64)
    monkeypatch.setattr(qualifier.subprocess,'run',Mock(return_value=Mock(returncode=0)))
    mutate=Mock(side_effect=AssertionError('Busy port must not be interrupted'))
    monkeypatch.setattr(qualifier,'adb',mutate)
    with pytest.raises(RuntimeError,match='port is occupied'):
        qualifier.qualify(Path('app.apk'),Path('test.apk'),Path('aapt'),tmp_path)
    mutate.assert_not_called()
