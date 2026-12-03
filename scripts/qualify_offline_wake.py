"""Synthetic offline wake evaluation in a fresh test-only Android package."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time
from uuid import uuid4
from scripts.qualify_android_reminders import adb, packages, voice_fingerprint, apk_identity, TARGET, TEST


def qualify(apk,test_apk,payload,aapt,logs):
    if apk_identity(aapt,apk)!=TARGET or apk_identity(aapt,test_apk)!=TEST:raise ValueError('Only disposable standard/test APKs')
    if {TARGET,TEST}&packages():raise RuntimeError('Refusing to replace existing test package data')
    before,serial=voice_fingerprint(),adb('get-serialno')
    hashes={TARGET:hashlib.sha256(apk.read_bytes()).hexdigest(),TEST:hashlib.sha256(test_apk.read_bytes()).hexdigest()}
    logs.mkdir(parents=True,exist_ok=True);log='/data/local/tmp/sora-offline-wake-'+uuid4().hex+'.log'
    receipt={'apk_hashes':hashes,'owned_log':log,'payload_sha256':hashlib.sha256(payload.read_bytes()).hexdigest(),'cleanup_complete':False}
    def save():(logs/'control_resources.json').write_text(json.dumps(receipt,indent=2)+'\n')
    save()
    try:
        adb('install',apk,timeout=120);adb('install',test_apk,timeout=90)
        adb('shell','run-as',TARGET,'mkdir','-p','files/wake-probe')
        with payload.open('rb') as stream:
            result=subprocess.run(['adb','-d','exec-in','run-as',TARGET,'tar','-xf','-','-C','files/wake-probe'],stdin=stream,capture_output=True,timeout=120)
        if result.returncode:raise RuntimeError('Synthetic model/payload transfer failed')
        adb('shell','run-as',TARGET,'touch','files/sora-wake-component-test-only')
        adb('shell','umask 077; nohup am instrument -w -r -e sora_disposable_wake_component 1 '
            '-e class com.miru.companion.OfflineWakeInstrumentedTest '+TEST+
            '/androidx.test.runner.AndroidJUnitRunner > '+log+' 2>&1 < /dev/null &')
        end=time.monotonic()+180
        while time.monotonic()<end:
            output=adb('shell','cat',log,timeout=10)
            if 'INSTRUMENTATION_CODE:' in output or 'INSTRUMENTATION_FAILED' in output:
                (logs/'instrumentation.txt').write_text(output+'\n')
                if 'OK (1 test)' not in output or 'FAILURES!!!' in output:
                    result=subprocess.run(['adb','-d','shell','run-as',TARGET,'cat','files/wake-component-report.json'],capture_output=True,text=True,timeout=10)
                    if result.returncode==0:(logs/'failed_component_report.json').write_text(result.stdout)
                    raise RuntimeError('Synthetic wake qualification failed; inspect external bounded logs')
                break
            time.sleep(.5)
        else:raise RuntimeError('Synthetic wake qualification timed out')
        report=json.loads(adb('shell','run-as',TARGET,'cat','files/wake-component-report.json'))
        for key in ['microphone_permission_granted','real_audio_recorded','voice_or_owner_data_accessed','continuous_real_wake_or_battery_proven']:
            if report.get(key) is not False:raise RuntimeError('Wake-probe scope not verified')
        if report.get('all_expected_results_matched') is not True or not 0<=report['wall_realtime_factor']<1:
            raise RuntimeError('Wake component did not meet synthetic correctness/realtime gate')
    finally:
        if adb('get-serialno')!=serial:raise RuntimeError('Reconnect same phone for test cleanup')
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
    if {TARGET,TEST}&packages() or voice_fingerprint()!=before:raise RuntimeError('Test cleanup/daily APK preservation failed')
    return {'ok':True,**report,'daily_apk_unchanged_and_not_stopped':True,'test_packages_removed':True,'apk_hashes':hashes,'payload_sha256':receipt['payload_sha256']}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ['apk','test-apk','payload','aapt','raw-logs','output']:p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args();r=qualify(a.apk,a.test_apk,a.payload,a.aapt,a.raw_logs)
    a.output.parent.mkdir(parents=True,exist_ok=True);text=json.dumps(r,indent=2)+'\n';a.output.write_text(text);print(text,end='')


if __name__=='__main__':main()
