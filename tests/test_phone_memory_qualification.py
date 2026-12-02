from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
from scripts import qualify_phone_memory_editor as q


@pytest.mark.parametrize('existing',[q.TARGET,q.TEST])
def test_existing_apps_not_replaced(tmp_path,monkeypatch,existing):
    monkeypatch.setattr(q,'apk_identity',lambda _,p:q.TARGET if p.name=='app.apk' else q.TEST)
    monkeypatch.setattr(q,'packages',lambda:{existing})
    mutation=Mock(side_effect=AssertionError('Existing app must remain'));monkeypatch.setattr(q,'adb',mutation)
    with pytest.raises(RuntimeError,match='Refusing to replace'):
        q.qualify(Path('app.apk'),Path('test.apk'),Path('aapt'),tmp_path)
    mutation.assert_not_called()


def test_voice_apk_and_occupied_backend_stop_before_any_device_mutation(tmp_path,monkeypatch):
    mutation=Mock(side_effect=AssertionError('Must not change app'));monkeypatch.setattr(q,'adb',mutation)
    monkeypatch.setattr(q,'apk_identity',lambda *_:'com.miru.companion.phoneprobe')
    with pytest.raises(RuntimeError,match='disposable standard'):
        q.qualify(Path('app.apk'),Path('test.apk'),Path('aapt'),tmp_path)
    monkeypatch.setattr(q,'apk_identity',lambda _,p:q.TARGET if p.name=='app.apk' else q.TEST)
    monkeypatch.setattr(q,'packages',lambda:set())
    monkeypatch.setattr(q.subprocess,'run',Mock(return_value=SimpleNamespace(returncode=0)))
    with pytest.raises(RuntimeError,match='backend occupied'):
        q.qualify(Path('app.apk'),Path('test.apk'),Path('aapt'),tmp_path)
    mutation.assert_not_called()


def test_detached_case_recovers_a_brief_control_disconnect_without_rerunning(tmp_path,monkeypatch):
    launch=Mock();monkeypatch.setattr(q,'adb',launch)
    output='OK (1 test)\nINSTRUMENTATION_CODE: -1\n'
    poll=Mock(side_effect=[SimpleNamespace(returncode=1,stdout='',stderr='offline'),SimpleNamespace(returncode=0,stdout=output,stderr='')])
    monkeypatch.setattr(q.subprocess,'run',poll);monkeypatch.setattr(q.time,'sleep',lambda _:None)
    logs=[];q.run_case(q.CASES[0],tmp_path,logs)
    assert launch.call_count==1 and poll.call_count==2 and len(logs)==1
    assert (tmp_path/(q.CASES[0]+'.txt')).read_text()==output


def test_failed_case_is_not_reported_as_success_or_silently_retried(tmp_path,monkeypatch):
    launch=Mock();monkeypatch.setattr(q,'adb',launch)
    monkeypatch.setattr(q.subprocess,'run',Mock(return_value=SimpleNamespace(returncode=0,stdout='FAILURES!!!\nINSTRUMENTATION_CODE: -1',stderr='')))
    with pytest.raises(RuntimeError,match='device case failed'):q.run_case(q.CASES[0],tmp_path,[])
    assert launch.call_count==1


def test_cleanup_refuses_to_delete_a_replaced_or_unrecognized_app(tmp_path,monkeypatch):
    apk=tmp_path/'app.apk';apk.write_bytes(b'expected')
    monkeypatch.setattr(q,'packages',lambda:{q.TARGET})
    def adb(*args,**kwargs):
        if args==('get-serialno',):return 'synthetic-device'
        if args[1:3]==('pm','path'):return 'package:/data/app/synthetic/base.apk'
        if args[1]=='sha256sum':return '0'*64+' file'
        if 'test' in args:return ''
        raise AssertionError('Must not uninstall, force-stop or delete logs')
    monkeypatch.setattr(q,'adb',adb)
    with pytest.raises(RuntimeError,match='unrecognized app'):
        q.cleanup_owned(apk,apk,[],'synthetic-device')
