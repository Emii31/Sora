"""Qualify voice drafts/native review using synthetic contacts and intercepted intents."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time
from uuid import uuid4
from scripts.qualify_android_reminders import adb, packages, voice_fingerprint, apk_identity, TARGET, TEST


def qualify(apk,test_apk,aapt,logs):
    if apk_identity(aapt,apk)!=TARGET or apk_identity(aapt,test_apk)!=TEST:
        raise ValueError('Use only fresh disposable standard/test packages')
    if {TARGET,TEST}&packages():raise RuntimeError('Existing app/test data must not be replaced')
    occupied=subprocess.run(['adb','-d','shell','curl','--silent','--max-time','2','http://127.0.0.1:15050/api/health'],capture_output=True,timeout=6)
    if occupied.returncode==0:raise RuntimeError('Disposable test port already occupied')
    before,serial=voice_fingerprint(),adb('get-serialno')
    hashes={TARGET:hashlib.sha256(apk.read_bytes()).hexdigest(),TEST:hashlib.sha256(test_apk.read_bytes()).hexdigest()}
    logs.mkdir(parents=True,exist_ok=True);log='/data/local/tmp/sora-voice-phone-'+uuid4().hex+'.log'
    receipt={'apk_hashes':hashes,'owned_log':log,'cleanup_complete':False}
    def save(): (logs/'control_resources.json').write_text(json.dumps(receipt,indent=2)+'\n')
    save()
    try:
        adb('install',apk,timeout=120);adb('install',test_apk,timeout=90)
        adb('shell','run-as',TARGET,'mkdir','-p','files')
        adb('shell','run-as',TARGET,'touch','files/sora-voice-phone-test-only')
        adb('shell','umask 077; nohup am instrument -w -r -e sora_disposable_voice_phone 1 '
            '-e class com.miru.companion.VoicePhoneRequestsInstrumentedTest '+TEST+
            '/androidx.test.runner.AndroidJUnitRunner > '+log+' 2>&1 < /dev/null &')
        end=time.monotonic()+180
        while time.monotonic()<end:
            output=adb('shell','cat',log,timeout=10)
            if 'INSTRUMENTATION_CODE:' in output or 'INSTRUMENTATION_FAILED' in output:
                (logs/'instrumentation.txt').write_text(output+'\n')
                if 'OK (1 test)' not in output or 'FAILURES!!!' in output:raise RuntimeError('Synthetic phone-request device check failed')
                break
            time.sleep(.5)
        else:raise RuntimeError('Synthetic phone-request device check timed out')
        report=json.loads(adb('shell','run-as',TARGET,'cat','files/voice-phone-report.json'))
        positive={'real_voice_routes','exact_native_review','selected_contact_entry_cancelled_before_picker','native_cancel_persisted','dialer_and_sms_intercepted','one_time_release_state','session_change_closed_list'}
        negative={'calls_or_messages_sent','real_contacts_accessed','voice_models_or_microphone_used'}
        if (set(report)!=positive|negative|{'separate_loopback_port'} or any(report.get(k) is not True for k in positive)
                or any(report.get(k) is not False for k in negative) or report['separate_loopback_port']!=15050):raise RuntimeError('Incomplete device evidence')
    finally:
        if adb('get-serialno')!=serial:raise RuntimeError('Reconnect the same phone for disposable cleanup')
        installed=packages()
        for name in (TEST,TARGET):
            if name not in installed:continue
            location=adb('shell','pm','path',name).removeprefix('package:')
            if (not re.fullmatch(r'/data/app/[A-Za-z0-9_~/=.+-]+/base\.apk',location)
                    or adb('shell','sha256sum',location).split()[0]!=hashes[name]):raise RuntimeError('Refusing removal of an unrecognized test package')
        adb('shell','rm','-f',log)
        for name in (TEST,TARGET):
            if name in installed:adb('uninstall',name,timeout=45)
        receipt['cleanup_complete']=True;save()
    if {TARGET,TEST}&packages() or voice_fingerprint()!=before:raise RuntimeError('Cleanup or approved APK preservation failed')
    return {'ok':True,**report,'approved_voice_app_unchanged_and_not_stopped':True,'test_packages_removed':True,'apk_hashes':hashes}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ['apk','test-apk','aapt','raw-logs','output']:p.add_argument('--'+key,type=Path,required=True)
    a=p.parse_args();r=qualify(a.apk,a.test_apk,a.aapt,a.raw_logs)
    a.output.parent.mkdir(parents=True,exist_ok=True);text=json.dumps(r,indent=2)+'\n';a.output.write_text(text);print(text,end='')


if __name__=='__main__':main()
