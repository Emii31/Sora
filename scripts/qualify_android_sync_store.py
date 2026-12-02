"""Qualify only synthetic Android Keystore state; no foreground Activity or network."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from scripts.qualify_android_reminders import adb,packages,voice_fingerprint,apk_identity,TARGET,TEST

CLASS='com.miru.companion.MemorySyncStoreInstrumentedTest'


def qualify(apk,test_apk,aapt,raw_logs):
    if apk_identity(aapt,apk)!=TARGET or apk_identity(aapt,test_apk)!=TEST:
        raise RuntimeError('Use the disposable standard app/test APKs only')
    if {TARGET,TEST}&packages():raise RuntimeError('Refusing to replace existing app/test data')
    voice=voice_fingerprint();raw_logs.mkdir(parents=True,exist_ok=True)
    try:
        adb('install',apk,timeout=120);adb('install',test_apk,timeout=90)
        adb('shell','run-as',TARGET,'mkdir','-p','files')
        adb('shell','run-as',TARGET,'touch','files/sora-sync-store-test-only')
        for method in ('encryptedStoreIntegrityAndAccountSeparation','encryptedPendingStateSurvivesProcessRestart',
                       'pythonAdapterLoadsAndCallsNativeBridge'):
            if method.endswith('Restart'):adb('shell','am','force-stop',TARGET)
            result=subprocess.run(['adb','-d','shell','am','instrument','-w','-r','-e','sora_disposable_sync_store_test','1',
                '-e','class',CLASS+'#'+method,TEST+'/androidx.test.runner.AndroidJUnitRunner'],capture_output=True,text=True,timeout=90)
            output=result.stdout+result.stderr;(raw_logs/(method+'.txt')).write_text(output)
            if result.returncode or 'OK (1 test)' not in output or 'FAILURES!!!' in output:
                raise RuntimeError('Synthetic sync store device case failed: '+method)
    finally:
        installed=packages()
        for name in (TEST,TARGET):
            if name in installed:adb('uninstall',name,timeout=45)
    if {TARGET,TEST}&packages():raise RuntimeError('Test package cleanup incomplete')
    if voice_fingerprint()!=voice:raise RuntimeError('Approved voice APK changed')
    return {'ok':True,'physical_android_keystore':True,'ciphertext_excludes_synthetic_plaintext':True,
        'key_not_exportable':True,'tampered_ciphertext_refused':True,'different_account_key_refused':True,
        'encrypted_pending_state_survives_process_restart':True,'explicit_clear_removes_profile':True,
        'android_python_module_and_java_callback_verified':True,
        'test_packages_removed':True,'approved_voice_apk_unchanged':True,'approved_voice_data_accessed':False,
        'foreground_activity_opened':False,'native_full_enrollment_tested':False,'real_memory_transferred':False,
        'app_apk_sha256':hashlib.sha256(apk.read_bytes()).hexdigest(),'test_apk_sha256':hashlib.sha256(test_apk.read_bytes()).hexdigest()}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('apk','test-apk','aapt','raw-logs','output'):parser.add_argument('--'+key,type=Path,required=True)
    args=parser.parse_args();result=qualify(args.apk,args.test_apk,args.aapt,args.raw_logs)
    text=json.dumps(result,indent=2)+'\n';args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(text);print(text,end='')


if __name__=='__main__':main()
