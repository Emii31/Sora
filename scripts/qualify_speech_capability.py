"""Probe platform speech metadata in a disposable app without microphone access."""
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
        raise ValueError('Only disposable standard/test APKs are accepted')
    if {TARGET,TEST}&packages():raise RuntimeError('Refusing existing disposable app/test data')
    before,serial=voice_fingerprint(),adb('get-serialno')
    hashes={TARGET:hashlib.sha256(apk.read_bytes()).hexdigest(),TEST:hashlib.sha256(test_apk.read_bytes()).hexdigest()}
    logs.mkdir(parents=True,exist_ok=True);log='/data/local/tmp/sora-speech-capability-'+uuid4().hex+'.log'
    receipt={'apk_hashes':hashes,'owned_log':log,'cleanup_complete':False}
    def save():(logs/'control_resources.json').write_text(json.dumps(receipt,indent=2)+'\n')
    save()
    try:
        adb('install',apk,timeout=120);adb('install',test_apk,timeout=90)
        adb('shell','run-as',TARGET,'mkdir','-p','files')
        adb('shell','run-as',TARGET,'touch','files/sora-speech-capability-test-only')
        adb('shell','umask 077; nohup am instrument -w -r -e sora_disposable_speech_capability 1 '
            '-e class com.miru.companion.HandsFreeCapabilityInstrumentedTest '+TEST+
            '/androidx.test.runner.AndroidJUnitRunner > '+log+' 2>&1 < /dev/null &')
        end=time.monotonic()+100
        while time.monotonic()<end:
            output=adb('shell','cat',log,timeout=10)
            if 'INSTRUMENTATION_CODE:' in output or 'INSTRUMENTATION_FAILED' in output:
                (logs/'instrumentation.txt').write_text(output+'\n')
                if 'OK (1 test)' not in output or 'FAILURES!!!' in output:raise RuntimeError('Capability probe assertions failed')
                break
            time.sleep(.5)
        else:raise RuntimeError('Capability probe timed out')
        report=json.loads(adb('shell','run-as',TARGET,'cat','files/speech-capability-report.json'))
        forbidden=['microphone_permission_granted','audio_recorded','recognition_started','model_download_requested',
                   'generic_recognizer_created','daily_app_or_data_accessed','continuous_wake_support_proven']
        if any(report.get(k) is not False for k in forbidden):raise RuntimeError('Probe scope not verified')
        if type(report.get('on_device_service_available')) is not bool or type(report.get('sdk')) is not int:
            raise RuntimeError('Incomplete capability report')
    finally:
        if adb('get-serialno')!=serial:raise RuntimeError('Reconnect the same phone to clean disposable probe apps')
        installed=packages()
        for name in (TEST,TARGET):
            if name not in installed:continue
            location=adb('shell','pm','path',name).removeprefix('package:')
            if (not re.fullmatch(r'/data/app/[A-Za-z0-9_~/=.+-]+/base\.apk',location)
                    or adb('shell','sha256sum',location).split()[0]!=hashes[name]):raise RuntimeError('Unrecognized test package; not removing')
        adb('shell','rm','-f',log)
        for name in (TEST,TARGET):
            if name in installed:adb('uninstall',name,timeout=45)
        receipt['cleanup_complete']=True;save()
    if {TARGET,TEST}&packages() or voice_fingerprint()!=before:raise RuntimeError('Probe cleanup or daily APK preservation failed')
    return {'ok':True,**report,'daily_apk_unchanged_and_not_stopped':True,'test_packages_removed':True,'apk_hashes':hashes}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ['apk','test-apk','aapt','raw-logs','output']:p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();r=qualify(a.apk,a.test_apk,a.aapt,a.raw_logs)
    a.output.parent.mkdir(parents=True,exist_ok=True);text=json.dumps(r,indent=2)+'\n';a.output.write_text(text);print(text,end='')


if __name__=='__main__':main()
