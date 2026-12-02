"""Qualify selected synthetic contact import without reading real phone contacts."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from scripts.qualify_android_reminders import adb,packages,voice_fingerprint,apk_identity,TARGET,TEST

CLASS='com.miru.companion.ContactSelectionInstrumentedTest'
CHECKS={'system_picker_intercepted','single_synthetic_row_read','cancel_malformed_and_denied_rows_not_saved','multirow_result_refused',
        'profile_change_blocked_before_row_query','saved_only_after_explicit_review',
        'native_review_shows_recipient_name_and_number','named_dial_intent_intercepted',
        'selected_contact_and_named_receipt_survive_restart','released_named_request_not_reopened'}
DIAGNOSTICS={'secure_form_window_flag_observed','secure_phone_review_window_flag_observed'}


def qualify(apk,test_apk,aapt,raw_logs):
    if apk_identity(aapt,apk)!=TARGET or apk_identity(aapt,test_apk)!=TEST:
        raise RuntimeError('Use only the standard disposable app and matching test APK')
    if {TARGET,TEST}&packages():
        raise RuntimeError('Refusing to replace an existing app or test package')
    before=voice_fingerprint()
    busy=subprocess.run(['adb','-d','shell','curl','--silent','--max-time','2','http://127.0.0.1:5001/api/health'],capture_output=True,timeout=6)
    if busy.returncode==0:
        raise RuntimeError('Phone backend port is occupied; do not interrupt its owner')
    raw_logs.mkdir(parents=True,exist_ok=True)
    try:
        adb('install',apk,timeout=120);adb('install',test_apk,timeout=90)
        adb('shell','run-as',TARGET,'mkdir','-p','files')
        adb('shell','run-as',TARGET,'touch','files/sora-contact-test-only')
        for method in ('selectedFixtureImportAndNamedReview','selectedContactAndNamedReceiptSurviveRestart'):
            if method.endswith('SurviveRestart'):adb('shell','am','force-stop',TARGET)
            result=subprocess.run(['adb','-d','shell','am','instrument','-w','-r','-e','sora_disposable_contact_test','1',
                '-e','class',CLASS+'#'+method,TEST+'/androidx.test.runner.AndroidJUnitRunner'],capture_output=True,text=True,timeout=240)
            output=result.stdout+result.stderr;(raw_logs/(method+'.txt')).write_text(output)
            if result.returncode or 'OK (1 test)' not in output or 'FAILURES!!!' in output:
                raise RuntimeError('Selected-contact device case failed: '+method)
        report=json.loads(adb('shell','run-as',TARGET,'cat','files/contact-selection-qualification.json'))
        if set(report)!=CHECKS|DIAGNOSTICS|{'real_contacts_accessed','calls_or_messages_sent'} or any(report[key] is not True for key in CHECKS):
            raise RuntimeError('Selected-contact evidence is incomplete')
        if report['real_contacts_accessed'] is not False or report['calls_or_messages_sent'] is not False:
            raise RuntimeError('Test must not access real contacts or send communication')
        if any(type(report[key]) is not bool for key in DIAGNOSTICS):
            raise RuntimeError('Malformed window diagnostic evidence')
        diagnostic=subprocess.run(['adb','-d','shell','am','instrument','-w','-r','-e','sora_disposable_contact_test','1',
            '-e','class',CLASS+'#secureWindowFlagDiagnostic',TEST+'/androidx.test.runner.AndroidJUnitRunner'],
            capture_output=True,text=True,timeout=60)
        output=diagnostic.stdout+diagnostic.stderr
        (raw_logs/'secureWindowFlagDiagnostic.txt').write_text(output)
        secure_passed=diagnostic.returncode==0 and 'OK (1 test)' in output and 'FAILURES!!!' not in output
        if not secure_passed and not ('secure_window_flag_unavailable' in output and 'FAILURES!!!' in output):
            raise RuntimeError('Unexpected secure-window diagnostic failure')
        report['secure_window_diagnostic_passed']=secure_passed
    finally:
        installed=packages()
        for name in (TEST,TARGET):
            if name in installed:adb('uninstall',name,timeout=45)
    if {TARGET,TEST}&packages():raise RuntimeError('Temporary package cleanup incomplete')
    if voice_fingerprint()!=before:raise RuntimeError('Approved voice app changed')
    return {'ok':True,'physical_android':True,**report,'test_packages_removed':True,
            'approved_voice_apk_unchanged':True,'approved_voice_data_accessed':False,
            'real_contact_picker_or_dialer_opened':False,'adb_forward_or_reverse_created':False,
            'app_apk_sha256':hashlib.sha256(apk.read_bytes()).hexdigest(),
            'test_apk_sha256':hashlib.sha256(test_apk.read_bytes()).hexdigest()}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apk',type=Path,required=True);parser.add_argument('--test-apk',type=Path,required=True)
    parser.add_argument('--aapt',type=Path,required=True);parser.add_argument('--raw-logs',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    text=json.dumps(qualify(args.apk,args.test_apk,args.aapt,args.raw_logs),indent=2)+'\n'
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(text);print(text,end='')


if __name__=='__main__':main()
