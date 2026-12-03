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
