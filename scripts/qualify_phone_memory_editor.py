"""Qualify phone-only memory correction in fresh disposable Android apps.

Detached, bounded instrumentation survives brief USB control reconnections.
No Wi-Fi, ADB forwarding/reversing, peer server or voice-model changes.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time
from uuid import uuid4
from scripts.qualify_android_reminders import adb,packages,voice_fingerprint,apk_identity,TARGET,TEST

CLASS='com.miru.companion.CoreMemoryEditorInstrumentedTest'
CASES=('editsConflictsAndExplicitBlockClear','failedSaveRetainsDraftAndAccountChangeClosesView','correctedMemorySurvivesProcessRestart')
CHECKS={'exact_unicode_edit_saved','stale_save_refused_draft_kept','latest_review_cancel_keeps_draft',
        'explicit_rebase_then_save','empty_save_requires_clear_confirmation','clear_cancel_preserves_memory',
        'clear_only_selected_block','conversation_and_archive_unchanged','failed_request_keeps_draft',
        'account_change_closes_private_view','corrected_and_cleared_memory_survives_restart'}


def private_json(path,value):
    path.write_text(json.dumps(value,indent=2)+'\n');path.chmod(0o600)


def run_case(method,raw_logs,owned_logs):
    if method not in CASES:raise ValueError('Unknown memory test')
    log='/data/local/tmp/sora-core-memory-'+uuid4().hex+'.log';owned_logs.append(log)
    command=('umask 077; nohup am instrument -w -r -e sora_disposable_memory_test 1 -e class '+CLASS+'#'+method+
             ' '+TEST+'/androidx.test.runner.AndroidJUnitRunner > '+log+' 2>&1 < /dev/null &')
    adb('shell',command)
    deadline=time.monotonic()+240
    while time.monotonic()<deadline:
        result=subprocess.run(['adb','-d','shell','cat',log],capture_output=True,text=True,timeout=8)
        output=result.stdout+result.stderr
        if result.returncode==0 and ('INSTRUMENTATION_CODE:' in output or 'INSTRUMENTATION_FAILED' in output):
            (raw_logs/(method+'.txt')).write_text(output)
            if 'OK (1 test)' not in output or 'FAILURES!!!' in output:
                raise RuntimeError('Phone memory device case failed: '+method)
            return
        time.sleep(.5)
    raise RuntimeError('Phone memory test timed out or USB control remained unavailable')


def cleanup_owned(apk,test_apk,logs,serial):
    if adb('get-serialno')!=serial:raise RuntimeError('Reconnect the same test phone for cleanup')
    installed=packages()
    if TARGET in installed:adb('shell','run-as',TARGET,'test','-f','files/sora-core-memory-test-only')
    for name,path in ((TARGET,apk),(TEST,test_apk)):
        if name not in installed:continue
        location=adb('shell','pm','path',name).removeprefix('package:')
        if not re.fullmatch(r'/data/app/[A-Za-z0-9_~/=.+-]+/base\.apk',location):raise RuntimeError('Unexpected installed test path')
        if adb('shell','sha256sum',location).split()[0]!=hashlib.sha256(path.read_bytes()).hexdigest():
            raise RuntimeError('Refusing to remove an unrecognized app')
    if TARGET in installed:adb('shell','am','force-stop',TARGET)
    for log in logs:
        if not re.fullmatch(r'/data/local/tmp/sora-core-memory-[a-f0-9]{32}\.log',log):raise ValueError('Invalid owned log path')
        adb('shell','rm','-f',log)
    for name in (TEST,TARGET):
        if name in installed:adb('uninstall',name,timeout=45)


def qualify(apk,test_apk,aapt,raw_logs):
    if apk_identity(aapt,apk)!=TARGET or apk_identity(aapt,test_apk)!=TEST:raise RuntimeError('Use only disposable standard app/test APKs')
    if {TARGET,TEST}&packages():raise RuntimeError('Refusing to replace existing app or test data')
    busy=subprocess.run(['adb','-d','shell','curl','--silent','--max-time','2','http://127.0.0.1:5001/api/health'],capture_output=True,timeout=6)
    if busy.returncode==0:raise RuntimeError('Phone backend occupied; do not stop its owner')
    if not adb('shell','command','-v','nohup'):raise RuntimeError('Detached test control unavailable')
    voice=voice_fingerprint();serial=adb('get-serialno');raw_logs.mkdir(parents=True,exist_ok=True,mode=0o700)
    owned_logs=[];receipt={'serial':serial,'app_apk_sha256':hashlib.sha256(apk.read_bytes()).hexdigest(),
        'test_apk_sha256':hashlib.sha256(test_apk.read_bytes()).hexdigest(),'owned_logs':owned_logs,'cleanup_complete':False}
    private_json(raw_logs/'control_resources.json',receipt)
    try:
        adb('install',apk,timeout=120);adb('install',test_apk,timeout=90)
        adb('shell','run-as',TARGET,'mkdir','-p','files');adb('shell','run-as',TARGET,'touch','files/sora-core-memory-test-only')
        for method in CASES:
            if method=='correctedMemorySurvivesProcessRestart':adb('shell','am','force-stop',TARGET)
            # Save each owned log immediately even if a later control operation fails.
            try:run_case(method,raw_logs,owned_logs)
            finally:private_json(raw_logs/'control_resources.json',receipt)
        report=json.loads(adb('shell','run-as',TARGET,'cat','files/memory-editor-report.json'))
        if set(report)!=CHECKS|{'real_owner_data_accessed'} or any(report[k] is not True for k in CHECKS) or report['real_owner_data_accessed'] is not False:
            raise RuntimeError('Incomplete phone memory report')
    finally:
        cleanup_owned(apk,test_apk,owned_logs,serial)
        receipt['cleanup_complete']=True;private_json(raw_logs/'control_resources.json',receipt)
    if {TARGET,TEST}&packages():raise RuntimeError('Temporary test package cleanup incomplete')
    if voice_fingerprint()!=voice:raise RuntimeError('Approved voice APK changed')
    return {'ok':True,'physical_phone_local_memory_editor':True,**report,
            'test_packages_removed':True,'approved_voice_apk_unchanged':True,'approved_voice_data_accessed':False,
            'wifi_or_peer_used':False,'adb_forward_or_reverse_created':False,'microphone_or_voice_model_tested':False,
            'app_apk_sha256':receipt['app_apk_sha256'],'test_apk_sha256':receipt['test_apk_sha256']}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('apk','test-apk','aapt','raw-logs','output'):parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args();value=qualify(args.apk,args.test_apk,args.aapt,args.raw_logs)
    text=json.dumps(value,indent=2)+'\n';args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(text);print(text,end='')


if __name__=='__main__':main()
