"""Fresh disposable Motorola CPU wake-model parity test; no capture or daily update."""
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
    if apk_identity(aapt,apk)!=TARGET or apk_identity(aapt,test_apk)!=TEST:
        raise ValueError('Only disposable standard/test APKs allowed')
    if {TARGET,TEST}&packages():raise RuntimeError('Existing test packages must not be overwritten')
    before,serial=voice_fingerprint(),adb('get-serialno')
    hashes={TARGET:hashlib.sha256(apk.read_bytes()).hexdigest(),TEST:hashlib.sha256(test_apk.read_bytes()).hexdigest()}
    logs.mkdir(parents=True,exist_ok=True);log='/data/local/tmp/sora-onnx-wake-'+uuid4().hex+'.log'
    receipt={'apk_hashes':hashes,'payload_sha256':hashlib.sha256(payload.read_bytes()).hexdigest(),'cleanup_complete':False,'owned_log':log}
    def save():(logs/'control_resources.json').write_text(json.dumps(receipt,indent=2)+'\n')
    save()
    try:
        adb('install',apk,timeout=120);adb('install',test_apk,timeout=90)
        adb('shell','run-as',TARGET,'mkdir','-p','files/onnx-wake-probe')
        with payload.open('rb') as stream:
            result=subprocess.run(['adb','-d','exec-in','run-as',TARGET,'tar','-xf','-','-C','files/onnx-wake-probe'],stdin=stream,capture_output=True,timeout=90)
        if result.returncode:raise RuntimeError('Synthetic payload transfer failed')
        adb('shell','run-as',TARGET,'touch','files/sora-onnx-wake-test-only')
        adb('shell','umask 077; nohup am instrument -w -r -e sora_disposable_onnx_wake 1 -e class com.miru.companion.OnnxWakeProbeInstrumentedTest '+TEST+'/androidx.test.runner.AndroidJUnitRunner > '+log+' 2>&1 < /dev/null &')
        end=time.monotonic()+180
        while time.monotonic()<end:
            output=adb('shell','cat',log,timeout=10)
            if 'INSTRUMENTATION_CODE:' in output or 'INSTRUMENTATION_FAILED' in output:
                (logs/'instrumentation.txt').write_text(output+'\n')
                if 'OK (1 test)' not in output or 'FAILURES!!!' in output:
                    raw=subprocess.run(['adb','-d','shell','run-as',TARGET,'cat','files/onnx-wake-report.json'],capture_output=True,text=True,timeout=10)
                    if raw.returncode==0:(logs/'failed_report.json').write_text(raw.stdout)
                    raise RuntimeError('ONNX phone parity qualification failed; inspect bounded synthetic log')
                break
            time.sleep(.5)
        else:raise RuntimeError('ONNX phone qualification timed out')
        report=json.loads(adb('shell','run-as',TARGET,'cat','files/onnx-wake-report.json'))
        if not 0<=report['max_host_abs_error']<.01 or not 0<=report['wall_realtime_factor']<1:
            raise RuntimeError('Phone parity/realtime gate failed')
        for key in ['microphone_opened','personal_audio_used','daily_app_changed','owner_voice_or_battery_proven']:
            if report.get(key) is not False:raise RuntimeError('Synthetic-only scope failed')
    finally:
        if adb('get-serialno')!=serial:raise RuntimeError('Reconnect same phone for test cleanup')
        installed=packages()
        for name in (TEST,TARGET):
            if name not in installed:continue
            location=adb('shell','pm','path',name).removeprefix('package:')
            if not re.fullmatch(r'/data/app/[A-Za-z0-9_~/=.+-]+/base\.apk',location) or adb('shell','sha256sum',location).split()[0]!=hashes[name]:
                raise RuntimeError('Unknown test package; not removing')
        adb('shell','rm','-f',log)
        for name in (TEST,TARGET):
            if name in installed:adb('uninstall',name,timeout=45)
        receipt['cleanup_complete']=True;save()
    if {TARGET,TEST}&packages() or voice_fingerprint()!=before:raise RuntimeError('Cleanup or daily APK preservation failed')
    return {'ok':True,**report,'daily_apk_unchanged':True,'test_packages_removed':True,'apk_hashes':hashes,'payload_sha256':receipt['payload_sha256']}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('apk','test-apk','payload','aapt','raw-logs','output'):p.add_argument('--'+name,type=Path,required=True)
    args=p.parse_args();result=qualify(args.apk,args.test_apk,args.payload,args.aapt,args.raw_logs)
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':main()
