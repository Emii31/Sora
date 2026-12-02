from pathlib import Path
from unittest.mock import Mock
import pytest
from scripts import qualify_android_sync_store as q


@pytest.mark.parametrize('existing',[q.TARGET,q.TEST])
def test_existing_apps_not_replaced(tmp_path,monkeypatch,existing):
    monkeypatch.setattr(q,'apk_identity',lambda _,p:q.TARGET if p.name=='app.apk' else q.TEST)
    monkeypatch.setattr(q,'packages',lambda:{existing})
    mutate=Mock(side_effect=AssertionError('Must not change existing app'));monkeypatch.setattr(q,'adb',mutate)
    with pytest.raises(RuntimeError,match='Refusing to replace'):
        q.qualify(Path('app.apk'),Path('test.apk'),Path('aapt'),tmp_path)
    mutate.assert_not_called()


def test_voice_or_wrong_apk_not_installed(tmp_path,monkeypatch):
    monkeypatch.setattr(q,'apk_identity',lambda *_:'com.miru.companion.phoneprobe')
    mutate=Mock(side_effect=AssertionError('Must not change approved voice'));monkeypatch.setattr(q,'adb',mutate)
    with pytest.raises(RuntimeError,match='disposable standard'):
        q.qualify(Path('app.apk'),Path('test.apk'),Path('aapt'),tmp_path)
    mutate.assert_not_called()
