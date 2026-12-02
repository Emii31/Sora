from pathlib import Path
from unittest.mock import Mock
import pytest
from scripts import qualify_native_memory_sync as q


@pytest.mark.parametrize('existing',[q.TARGET,q.TEST])
def test_existing_app_never_replaced(tmp_path,monkeypatch,existing):
    monkeypatch.setattr(q,'apk_identity',lambda _,p:q.TARGET if p.name=='app.apk' else q.TEST)
    monkeypatch.setattr(q,'packages',lambda:{existing})
    mutate=Mock(side_effect=AssertionError('Existing app must remain'));monkeypatch.setattr(q,'adb',mutate)
    with pytest.raises(RuntimeError,match='Refusing to replace'):
        q.qualify(Path('app.apk'),Path('test.apk'),Path('aapt'),tmp_path)
    mutate.assert_not_called()


def test_wrong_voice_apk_or_busy_backend_stop_before_install(tmp_path,monkeypatch):
    monkeypatch.setattr(q,'apk_identity',lambda *_:'com.miru.companion.phoneprobe')
    mutate=Mock(side_effect=AssertionError('Must not install or map'));monkeypatch.setattr(q,'adb',mutate)
    with pytest.raises(RuntimeError,match='disposable standard'):
        q.qualify(Path('app.apk'),Path('test.apk'),Path('aapt'),tmp_path)
    monkeypatch.setattr(q,'apk_identity',lambda _,p:q.TARGET if p.name=='app.apk' else q.TEST)
    monkeypatch.setattr(q,'packages',lambda:set());monkeypatch.setattr(q,'voice_fingerprint',lambda:'a'*64)
    monkeypatch.setattr(q.subprocess,'run',Mock(return_value=Mock(returncode=0)))
    with pytest.raises(RuntimeError,match='backend port occupied'):
        q.qualify(Path('app.apk'),Path('test.apk'),Path('aapt'),tmp_path)
    mutate.assert_not_called()
