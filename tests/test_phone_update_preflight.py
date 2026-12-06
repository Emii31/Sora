import os
from pathlib import Path
import zipfile
import pytest
from scripts import promote_phone_debug_update as update


def apk(path,lib=b'approved',manifest=b'{}'):
    with zipfile.ZipFile(path,'w') as z:
        z.writestr('lib/arm64-v8a/libvoice_speech.so',lib)
        z.writestr('assets/debug-voice-models.json',manifest)


@pytest.fixture
def candidates(tmp_path,monkeypatch):
    old,new=tmp_path/'old.apk',tmp_path/'new.apk';apk(old);apk(new)
    def command(args,**kwargs):
        if args[1]=='dump':return b"package: name='com.miru.companion.phoneprobe' versionCode='7'"
        return b'certificate SHA-256 digest: '+b'a'*64
    monkeypatch.setattr(update,'command',command)
    return old,new


def test_only_same_identity_and_native_voice_can_pass_preflight(candidates):
    old,new=candidates
    assert update.validate(new,old,Path('aapt'),Path('signer'))==1
    apk(new,lib=b'different voice')
    with pytest.raises(ValueError,match='native library'):update.validate(new,old,Path('aapt'),Path('signer'))


@pytest.fixture
def reviewed_asr_worker(candidates,tmp_path):
    import hashlib,json
    old,new=candidates
    def build(path,worker,voice=b'approved',manifest=b'{}',extra=False):
        with zipfile.ZipFile(path,'w') as z:
            z.writestr('lib/arm64-v8a/libvoice_speech.so',voice)
            z.writestr('lib/arm64-v8a/libvoice_asr.so',worker)
            z.writestr('assets/debug-voice-models.json',manifest)
            if extra:z.writestr('lib/arm64-v8a/extra.so',b'unreviewed')
    build(old,b'old recognizer');build(new,b'qualified recognizer')
    allowance=tmp_path/'worker.json'
    allowance.write_text(json.dumps({'library':'lib/arm64-v8a/libvoice_asr.so',
        'previous_sha256':hashlib.sha256(b'old recognizer').hexdigest(),
        'candidate_sha256':hashlib.sha256(b'qualified recognizer').hexdigest(),
        'previous_apk_sha256':update.digest(old),'candidate_apk_sha256':update.digest(new),
        'model_manifest_sha256':hashlib.sha256(b'{}').hexdigest()}))
    return old,new,allowance,build


def test_asr_worker_requires_explicit_exact_review(reviewed_asr_worker):
    old,new,allowance,_=reviewed_asr_worker
    with pytest.raises(ValueError,match='native library'):update.validate(new,old,Path('aapt'),Path('signer'))
    assert update.validate(new,old,Path('aapt'),Path('signer'),asr_worker=allowance)==2


@pytest.mark.parametrize('key',['library','previous_sha256','candidate_sha256','previous_apk_sha256','candidate_apk_sha256','model_manifest_sha256'])
def test_asr_worker_review_is_bound_to_every_exact_digest(reviewed_asr_worker,key):
    import json
    old,new,allowance,_=reviewed_asr_worker;value=json.loads(allowance.read_text())
    value[key]='lib/arm64-v8a/libvoice_speech.so' if key=='library' else '0'*64
    allowance.write_text(json.dumps(value))
    with pytest.raises(ValueError,match='exact reviewed'):update.validate(new,old,Path('aapt'),Path('signer'),asr_worker=allowance)


@pytest.mark.parametrize('mutation',['voice','manifest','extra'])
def test_asr_worker_allowance_never_authorizes_other_bytes(reviewed_asr_worker,mutation):
    import json
    old,new,allowance,build=reviewed_asr_worker
    args={'voice':b'changed synthesis'} if mutation=='voice' else {'manifest':b'changed models'} if mutation=='manifest' else {'extra':True}
    build(new,b'qualified recognizer',**args)
    value=json.loads(allowance.read_text());value['candidate_apk_sha256']=update.digest(new);allowance.write_text(json.dumps(value))
    with pytest.raises(ValueError,match='exact reviewed'):update.validate(new,old,Path('aapt'),Path('signer'),asr_worker=allowance)


@pytest.mark.parametrize('other',['asr_model','wake_additions','custom_wake_additions'])
def test_asr_worker_allowance_cannot_be_combined(reviewed_asr_worker,other):
    old,new,allowance,_=reviewed_asr_worker
    with pytest.raises(ValueError,match='Do not combine'):
        update.validate(new,old,Path('aapt'),Path('signer'),asr_worker=allowance,**{other:allowance})


def test_asr_worker_promotion_reports_one_changed_worker_honestly(tmp_path,monkeypatch):
    from unittest.mock import Mock
    old=tmp_path/'old.apk';old.write_bytes(b'old');new=tmp_path/'new.apk';new.write_bytes(b'new')
    parent=tmp_path/'private';parent.mkdir(mode=0o700);allowance=tmp_path/'review.json'
    validate=Mock(return_value=32);monkeypatch.setattr(update,'validate',validate)
    monkeypatch.setattr(update,'ready',lambda *_:'synthetic-token')
    monkeypatch.setattr(update,'snapshot',lambda _:{'history_count':1})
    monkeypatch.setattr(update,'quiesce_for_backup',lambda:None)
    monkeypatch.setattr(update,'root_directories',lambda:['files','shared_prefs'])
    monkeypatch.setattr(update,'backup_data',lambda *_:'a'*64)
    monkeypatch.setattr(update,'tar_digest',lambda *_:'a'*64)
    def adb(*args,**kwargs):
        if args[:3]==('shell','pm','path'):return b'package:/data/app/synthetic/base.apk'
        if args[:2]==('shell','sha256sum'):return (update.digest(old)+' file').encode()
        if args[:3]==('exec-out','run-as',update.PACKAGE):return b'1 files\n1 shared_prefs\n'
        raise AssertionError('Unexpected device operation')
    monkeypatch.setattr(update,'adb',adb)
    monkeypatch.setattr(update.subprocess,'run',Mock(return_value=type('Result',(),{'returncode':0})()))
    result=update.promote(new,old,parent,Path('aapt'),Path('signer'),asr_worker=allowance)
    assert validate.call_args.args[-1]==allowance
    assert result['asr_worker_replaced'] and result['unchanged_existing_native_library_count']==31
    assert not result['all_native_libraries_identical'] and not result['all_existing_native_libraries_identical']
    assert not result['native_voice_libraries_and_model_manifest_identical']
    assert result['synthesis_and_other_existing_native_libraries_identical']
    assert result['all_model_manifest_entries_identical']
    assert result['complete_private_backup_verified'] and result['private_data_unchanged_immediately_after_install']


def test_model_manifest_cannot_be_silently_replaced(candidates):
    old,new=candidates;apk(new,manifest=b'changed')
    with pytest.raises(ValueError,match='model manifest'):update.validate(new,old,Path('aapt'),Path('signer'))


def test_wrong_package_is_refused_before_any_device_action(candidates,monkeypatch):
    old,new=candidates
    monkeypatch.setattr(update,'command',lambda *_:b"package: name='different.app' versionCode='7'")
    with pytest.raises(ValueError,match='approved phone package'):update.validate(new,old,Path('aapt'),Path('signer'))


def test_private_backup_location_requires_enforced_owner_permissions(tmp_path):
    parent=tmp_path/'backups';parent.mkdir(mode=0o700)
    target=update.private_directory(parent);assert target.stat().st_mode&0o777==0o700
    parent.chmod(0o755)
    with pytest.raises(ValueError,match='owner-only'):update.private_directory(parent)


@pytest.mark.parametrize('route',['https://example.com','/api/clear-all-records','/api/client-config'])
def test_verification_only_uses_fixed_read_routes(route):
    with pytest.raises(ValueError,match='Fixed verification route'):update.curl(route,'private-value')


def test_failed_private_backup_prevents_install_and_resumes_unchanged_app(tmp_path,monkeypatch):
    from unittest.mock import Mock
    old=tmp_path/'old.apk';old.write_bytes(b'old');new=tmp_path/'new.apk';new.write_bytes(b'new')
    parent=tmp_path/'private';parent.mkdir(mode=0o700)
    monkeypatch.setattr(update,'validate',lambda *_:1)
    monkeypatch.setattr(update,'ready',lambda *_:'synthetic-token')
    monkeypatch.setattr(update,'snapshot',lambda _:{'history_count':1})
    monkeypatch.setattr(update,'quiesce_for_backup',lambda:None)
    monkeypatch.setattr(update,'root_directories',lambda:['files','shared_prefs'])
    monkeypatch.setattr(update,'backup_data',Mock(side_effect=RuntimeError('Backup verification failed')))
    def adb(*args,**kwargs):
        if args[:3]==('shell','pm','path'):return b'package:/data/app/synthetic/base.apk'
        if args[:2]==('shell','sha256sum'):return (update.digest(old)+' file').encode()
        if args[:3]==('exec-out','run-as',update.PACKAGE):return b'1 files\n1 shared_prefs\n'
        if args[:3]==('shell','am','force-stop'):return b''
        raise AssertionError('Unexpected device mutation')
    monkeypatch.setattr(update,'adb',adb)
    run=Mock();monkeypatch.setattr(update.subprocess,'run',run)
    with pytest.raises(RuntimeError,match='Backup verification failed'):
        update.promote(new,old,parent,Path('aapt'),Path('signer'))
    assert run.call_count==1 and 'install' not in run.call_args.args[0]
    assert 'start' in run.call_args.args[0]


def test_explicit_asr_replacement_is_bound_to_file_and_cannot_change_synthesis(candidates,tmp_path):
    import hashlib,json
    old,new=candidates;weights=tmp_path/'recognition.bin';weights.write_bytes(b'new recognition')
    def manifest(data):return {'whisper.bin':{'size':len(data),'sha256':hashlib.sha256(data).hexdigest()},
                               'model/model.safetensors':{'size':100,'sha256':'unchanged'}}
    before=manifest(b'old recognition');after=manifest(weights.read_bytes())
    apk(old,manifest=json.dumps(before).encode());apk(new,manifest=json.dumps(after).encode())
    with pytest.raises(ValueError,match='model manifest'):update.validate(new,old,Path('aapt'),Path('signer'))
    assert update.validate(new,old,Path('aapt'),Path('signer'),weights)==1
    weights.write_bytes(b'tampered')
    with pytest.raises(ValueError,match='Recognition model'):update.validate(new,old,Path('aapt'),Path('signer'),weights)
    weights.write_bytes(b'new recognition');after['model/model.safetensors']['sha256']='changed'
    apk(new,manifest=json.dumps(after).encode())
    with pytest.raises(ValueError,match='Only the recognition'):update.validate(new,old,Path('aapt'),Path('signer'),weights)


def test_failed_recognition_transfer_checksum_never_replaces_old_model(tmp_path,monkeypatch):
    from unittest.mock import Mock
    weights=tmp_path/'model';weights.write_bytes(b'new recognition')
    run=Mock(return_value=type('Result',(),{'returncode':0})());monkeypatch.setattr(update.subprocess,'run',run)
    control=Mock(return_value=(('0'*64)+' file').encode());monkeypatch.setattr(update,'adb',control)
    with pytest.raises(RuntimeError,match='checksum failed'):update.replace_asr_weight(weights)
    assert not any('mv' in call.args for call in control.call_args_list)
    assert run.call_args.args[0][-3:-1]==['rm','-f']


def test_wake_additions_require_exact_review_and_cannot_replace_voice(candidates,tmp_path):
    import hashlib,json
    old,new=candidates
    libraries={'lib/arm64-v8a/libvosk.so':b'approved wake','lib/arm64-v8a/libjnidispatch.so':b'approved jna'}
    model=b'public model';metadata=json.dumps({'version':1,'model':'vosk-model-small-en-us-0.15',
        'files':{'am/final.mdl':{'size':len(model),'sha256':hashlib.sha256(model).hexdigest()}}}).encode()
    def candidate(voice=b'approved',bad_model=False):
        apk(new,lib=voice)
        with zipfile.ZipFile(new,'a') as z:
            for name,data in libraries.items():z.writestr(name,data)
            z.writestr('assets/foreground-wake/manifest.json',metadata)
            z.writestr('assets/foreground-wake/model/am/final.mdl',b'bad' if bad_model else model)
    approved=tmp_path/'wake.json';approved.write_text(json.dumps({'libraries':{k:hashlib.sha256(v).hexdigest() for k,v in libraries.items()},'model_manifest_sha256':hashlib.sha256(metadata).hexdigest()}))
    candidate()
    with pytest.raises(ValueError,match='unreviewed native'):update.validate(new,old,Path('aapt'),Path('signer'))
    assert update.validate(new,old,Path('aapt'),Path('signer'),wake_additions=approved)==1
    candidate(voice=b'changed voice')
    with pytest.raises(ValueError,match='approved native'):update.validate(new,old,Path('aapt'),Path('signer'),wake_additions=approved)
    candidate(bad_model=True)
    with pytest.raises(ValueError,match='checksum'):update.validate(new,old,Path('aapt'),Path('signer'),wake_additions=approved)
    candidate()
    with pytest.raises(ValueError,match='Do not combine'):update.validate(new,old,Path('aapt'),Path('signer'),asr_model=tmp_path/'unused',wake_additions=approved)


def test_existing_wake_assets_cannot_silently_change(candidates):
    import hashlib,json
    old,new=candidates;data=b'pinned';meta=json.dumps({'files':{'x':{'size':len(data),'sha256':hashlib.sha256(data).hexdigest()}}}).encode()
    for file in [old,new]:
        with zipfile.ZipFile(file,'a') as z:
            z.writestr('assets/foreground-wake/manifest.json',meta)
            z.writestr('assets/foreground-wake/model/x',data if file==old else b'changed')
    with pytest.raises(ValueError,match='Existing wake model asset'):update.validate(new,old,Path('aapt'),Path('signer'))


def test_custom_wake_additions_are_exact_and_preserve_voice(candidates,tmp_path):
    import hashlib,json
    old,new=candidates
    libraries={'lib/arm64-v8a/libonnxruntime.so':b'ort','lib/arm64-v8a/libonnxruntime4j_jni.so':b'jni'}
    assets={name:('synthetic '+name).encode() for name in ['models/hey_sora.onnx','models/melspectrogram.onnx','models/embedding_model.onnx','warm_features.f32']}
    meta=json.dumps({'version':1,'model':'hey_sora','threshold':.3,'files':{k:{'size':len(v),'sha256':hashlib.sha256(v).hexdigest()} for k,v in assets.items()}}).encode()
    review=tmp_path/'custom.json';review.write_text(json.dumps({'libraries':{k:hashlib.sha256(v).hexdigest() for k,v in libraries.items()},'model_manifest_sha256':hashlib.sha256(meta).hexdigest()}))
    def candidate(voice=b'approved',bad_asset=False):
        apk(new,lib=voice)
        with zipfile.ZipFile(new,'a') as z:
            for name,value in libraries.items():z.writestr(name,value)
            z.writestr('assets/custom-wake/manifest.json',meta)
            for name,value in assets.items():z.writestr('assets/custom-wake/'+name,b'bad' if bad_asset and name=='models/hey_sora.onnx' else value)
    candidate()
    with pytest.raises(ValueError,match='unreviewed native'):update.validate(new,old,Path('aapt'),Path('signer'))
    assert update.validate(new,old,Path('aapt'),Path('signer'),custom_wake_additions=review)==1
    candidate(voice=b'changed')
    with pytest.raises(ValueError,match='approved native'):update.validate(new,old,Path('aapt'),Path('signer'),custom_wake_additions=review)
    candidate(bad_asset=True)
    with pytest.raises(ValueError,match='checksum'):update.validate(new,old,Path('aapt'),Path('signer'),custom_wake_additions=review)
    for extra in [{'asr_model':tmp_path/'unused'},{'wake_additions':tmp_path/'unused'}]:
        with pytest.raises(ValueError,match='Do not combine'):update.validate(new,old,Path('aapt'),Path('signer'),custom_wake_additions=review,**extra)


def test_existing_custom_model_assets_are_preserved_without_addition_flag(candidates):
    import hashlib,json
    old,new=candidates;data=b'unchanged';metadata=json.dumps({'files':{'warm_features.f32':{'size':len(data),'sha256':hashlib.sha256(data).hexdigest()}}}).encode()
    for path in (old,new):
        with zipfile.ZipFile(path,'a') as z:
            z.writestr('assets/custom-wake/manifest.json',metadata)
            z.writestr('assets/custom-wake/warm_features.f32',data if path==old else b'corrupted')
    with pytest.raises(ValueError,match='Existing custom wake asset'):update.validate(new,old,Path('aapt'),Path('signer'))


def test_quiesce_refuses_other_foreground_without_home_or_stop(monkeypatch):
    calls=[]
    def adb(*args,**kwargs):calls.append(args);return b'topResumedActivity=com.example.other/.Main'
    monkeypatch.setattr(update,'adb',adb)
    with pytest.raises(RuntimeError,match='Keep Sora Voice Test'):update.quiesce_for_backup()
    assert calls==[('shell','dumpsys','activity','activities')]


def test_quiesce_waits_for_native_exit_then_stops_only_approved_package(monkeypatch):
    calls=[];states=iter([[update.PACKAGE,'libvoice_probe.so'],[update.PACKAGE],[]])
    def adb(*args,**kwargs):
        calls.append(args)
        return ('topResumedActivity='+update.ACTIVITY).encode() if args[:2]==('shell','dumpsys') else b''
    monkeypatch.setattr(update,'adb',adb);monkeypatch.setattr(update,'owned_process_names',lambda:next(states));monkeypatch.setattr(update.time,'sleep',lambda _:None)
    update.quiesce_for_backup()
    assert calls[1]==('shell','am','start','-a','android.intent.action.MAIN','-c','android.intent.category.HOME')
    assert calls[2]==('shell','am','force-stop',update.PACKAGE)
    assert len(calls)==3


def test_quiesce_does_not_force_kill_a_worker_that_ignores_lifecycle(monkeypatch):
    calls=[];clock=iter([0,9])
    def adb(*args,**kwargs):calls.append(args);return ('topResumedActivity='+update.ACTIVITY).encode()
    monkeypatch.setattr(update,'adb',adb);monkeypatch.setattr(update,'owned_process_names',lambda:['libvoice_speech.so']);monkeypatch.setattr(update.time,'monotonic',lambda:next(clock))
    with pytest.raises(RuntimeError,match='Voice workers did not stop'):update.quiesce_for_backup()
    assert not any('force-stop' in call for call in calls)


def test_owned_process_check_matches_exact_uid_not_other_apps(monkeypatch):
    def adb(*args,**kwargs):
        if args[1]=='cmd':return ('package:'+update.PACKAGE+' uid:10812\n').encode()
        return ('UID PID NAME\n10812 42 '+update.PACKAGE+'\n10812 43 libvoice_probe.so\n1081 44 other.app\n').encode()
    monkeypatch.setattr(update,'adb',adb)
    assert update.owned_process_names()==[update.PACKAGE,'libvoice_probe.so']


def test_owned_process_check_refuses_unparseable_ps(monkeypatch):
    monkeypatch.setattr(update,'adb',lambda *args,**kwargs:('package:'+update.PACKAGE+' uid:10812\n').encode() if args[1]=='cmd' else b'UID PID NAME\nunknown broken process\n')
    with pytest.raises(RuntimeError,match='Cannot verify app process'):update.owned_process_names()


def test_foreground_refusal_never_installs_or_reopens_over_other_app(tmp_path,monkeypatch):
    from unittest.mock import Mock
    old=tmp_path/'old.apk';old.write_bytes(b'old');new=tmp_path/'new.apk';new.write_bytes(b'new')
    parent=tmp_path/'private';parent.mkdir(mode=0o700)
    monkeypatch.setattr(update,'validate',lambda *_:1);monkeypatch.setattr(update,'ready',lambda *_:'synthetic-token')
    monkeypatch.setattr(update,'snapshot',lambda _:{'history_count':1})
    monkeypatch.setattr(update,'quiesce_for_backup',Mock(side_effect=update.ForegroundNotReady('Keep Sora Voice Test foreground')))
    def adb(*args,**kwargs):
        if args[:3]==('shell','pm','path'):return b'package:/data/app/synthetic/base.apk'
        if args[:2]==('shell','sha256sum'):return (update.digest(old)+' file').encode()
        raise AssertionError('No mutation after foreground changed')
    monkeypatch.setattr(update,'adb',adb);run=Mock();monkeypatch.setattr(update.subprocess,'run',run)
    with pytest.raises(update.ForegroundNotReady):update.promote(new,old,parent,Path('aapt'),Path('signer'))
    run.assert_not_called()
