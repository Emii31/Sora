"""Non-sending phone-action qualification in a fresh disposable Android package."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from scripts.qualify_android_reminders import adb, packages, voice_fingerprint, apk_identity, TARGET, TEST

CLASS='com.miru.companion.PhoneActionInstrumentedTest'
CHECKS={'permission_denial_kept_draft','generic_actual_notification','exact_native_review',
        'native_cancel_persisted','stale_notice_blocked','dial_and_sms_intents_intercepted',
        'released_request_survives_app_restart_without_repost','profile_switch_invalidates_native_client'}


def qualify(apk,test_apk,aapt,raw_logs):
    if apk_identity(aapt,apk)!=TARGET or apk_identity(aapt,test_apk)!=TEST:
        raise RuntimeError('Use only the standard disposable app and matching test APK')
    if {TARGET,TEST} & packages():
        raise RuntimeError('Refusing to replace an existing app, test package or its data')
    before=voice_fingerprint()
    occupied=subprocess.run(['adb','-d','shell','curl','--silent','--max-time','2',
                             'http://127.0.0.1:5001/api/health'],capture_output=True,timeout=6)
    if occupied.returncode==0:
        raise RuntimeError('Phone backend port is occupied; do not interrupt its owner')
    raw_logs.mkdir(parents=True,exist_ok=True)
    try:
        adb('install',apk,timeout=120)
        adb('install',test_apk,timeout=90)
        adb('shell','run-as',TARGET,'mkdir','-p','files')
        adb('shell','run-as',TARGET,'touch','files/sora-phone-action-test-only')
        adb('shell','pm','revoke',TARGET,'android.permission.POST_NOTIFICATIONS')
        for method in ('reviewCancelAndInterceptHandoffs','afterRestartReleasedRequestDoesNotReappear'):
            if method.startswith('after'):
                adb('shell','am','force-stop',TARGET)
            result=subprocess.run(['adb','-d','shell','am','instrument','-w','-r',
                '-e','sora_disposable_phone_action_test','1','-e','class',CLASS+'#'+method,
                TEST+'/androidx.test.runner.AndroidJUnitRunner'],capture_output=True,text=True,timeout=240)
            output=result.stdout+result.stderr
            (raw_logs/(method+'.txt')).write_text(output)
            if result.returncode or 'OK (1 test)' not in output or 'FAILURES!!!' in output:
                raise RuntimeError('Phone action device case failed: '+method)
        report=json.loads(adb('shell','run-as',TARGET,'cat','files/phone-action-qualification.json'))
        if set(report)!=CHECKS|{'messages_or_calls_sent'} or any(report[key] is not True for key in CHECKS) or report['messages_or_calls_sent'] is not False:
            raise RuntimeError('Phone action evidence is incomplete')
    finally:
        installed=packages()
        for name in (TEST,TARGET):
            if name in installed: adb('uninstall',name,timeout=45)
    if {TARGET,TEST} & packages():
        raise RuntimeError('Temporary package cleanup incomplete')
    if voice_fingerprint()!=before:
        raise RuntimeError('Approved voice app changed during qualification')
    return {'ok':True,'physical_android':True,**report,'test_packages_removed':True,
            'approved_voice_apk_unchanged':True,'approved_voice_data_accessed':False,
            'real_dialer_or_sms_app_opened':False,'adb_forward_or_reverse_created':False,
            'app_apk_sha256':hashlib.sha256(apk.read_bytes()).hexdigest(),
            'test_apk_sha256':hashlib.sha256(test_apk.read_bytes()).hexdigest()}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apk',type=Path,required=True)
    parser.add_argument('--test-apk',type=Path,required=True)
    parser.add_argument('--aapt',type=Path,required=True)
    parser.add_argument('--raw-logs',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    text=json.dumps(qualify(args.apk,args.test_apk,args.aapt,args.raw_logs),indent=2)+'\n'
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(text)
    print(text,end='')


if __name__=='__main__': main()
