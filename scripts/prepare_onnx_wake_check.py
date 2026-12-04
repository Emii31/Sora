"""Install a fresh owner-started wake checker, without opening it or granting capture."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import zipfile
from scripts.qualify_android_reminders import adb, packages, voice_fingerprint, apk_identity, TARGET, TEST
from scripts.promote_phone_debug_update import command


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['apk','aapt','apksigner','control','output']:p.add_argument('--'+name,type=Path,required=True)
    a=p.parse_args()
    if apk_identity(a.aapt,a.apk)!=TARGET:raise ValueError('Only the disposable standard package is allowed')
    if {TARGET,TEST}&packages():raise RuntimeError('Refusing to replace an existing app or its data')
    permissions=command([str(a.aapt),'dump','permissions',str(a.apk)]).decode()
    if "name='android.permission.INTERNET'" in permissions:raise ValueError('Wake checker must have no Internet permission')
    if "name='android.permission.RECORD_AUDIO'" not in permissions:raise ValueError('Missing owner-requested microphone permission')
    badging=command([str(a.aapt),'dump','badging',str(a.apk)]).decode()
    if "launchable-activity: name='com.miru.companion.OnnxWakeCheckActivity'" not in badging:
        raise ValueError('Unexpected launcher; never open the companion backend in this check')
    cert=command([str(a.apksigner),'verify','--print-certs',str(a.apk)]).decode()
    if '764b298f2653932d296689b82211254d64289ddb2926b289d1bfaafc2c6706cc' not in cert:
        raise ValueError('Different reviewed debug signer')
    with zipfile.ZipFile(a.apk) as archive:
        prefix='assets/onnx-wake-check/'
        manifest=json.loads(archive.read(prefix+'manifest.json'))
        expected={'models/hey_sora.onnx','models/melspectrogram.onnx','models/embedding_model.onnx','warm_features.f32'}
        if set(manifest['files'])!=expected or manifest['threshold']!=.3:raise ValueError('Different live-check configuration')
        for name,spec in manifest['files'].items():
            data=archive.read(prefix+name)
            if len(data)!=spec['size'] or hashlib.sha256(data).hexdigest()!=spec['sha256']:raise ValueError('Model asset mismatch')
        if manifest['files']['models/hey_sora.onnx']['sha256']!='abc15b8515dfd4f0ccfac88631f99e8c7e894653d0e6fc13f59a47c47cbc7adc':
            raise ValueError('Not the supplied owner model')
    before=voice_fingerprint();serial_hash=hashlib.sha256(adb('get-serialno').encode()).hexdigest()
    fingerprint=hashlib.sha256(a.apk.read_bytes()).hexdigest()
    if a.control.exists():raise ValueError('Preserve the previous ownership receipt before a new installation')
    a.control.parent.mkdir(parents=True,exist_ok=True)
    a.control.write_text(json.dumps({'package':TARGET,'apk_sha256':fingerprint,'serial_sha256':serial_hash,'cleanup_pending':True},indent=2)+'\n')
    adb('install',a.apk,timeout=120)
    location=adb('shell','pm','path',TARGET).removeprefix('package:')
    if not re.fullmatch(r'/data/app/[A-Za-z0-9_~/=.+-]+/base\.apk',location) or adb('shell','sha256sum',location).split()[0]!=fingerprint:
        raise RuntimeError('Installed test APK does not match')
    if voice_fingerprint()!=before:raise RuntimeError('Daily APK preservation check failed')
    report={'installed':True,'fresh_disposable_package':TARGET,'apk_sha256':fingerprint,'saved_threshold':.3,
        'internet_permission_absent':True,'daily_apk_unchanged':True,'opened_by_assistant':False,
        'microphone_started_by_assistant':False,'permission_granted_by_assistant':False,'owner_live_acceptance_pending':True}
    a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))


if __name__=='__main__':main()
