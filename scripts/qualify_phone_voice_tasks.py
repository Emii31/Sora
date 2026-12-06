"""Qualify synthetic voice-task routes without stopping the approved phone app."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time
from uuid import uuid4
from scripts.qualify_android_reminders import adb, packages, voice_fingerprint, apk_identity, TARGET, TEST


def qualify(apk, test_apk, aapt, logs):
    if apk_identity(aapt, apk) != TARGET or apk_identity(aapt, test_apk) != TEST:
        raise ValueError("Use only disposable standard-package app and test APKs")
    if {TARGET, TEST} & packages():
        raise RuntimeError("Refusing to replace existing app/test data")
    probe = subprocess.run(['adb', '-d', 'shell', 'curl', '--silent', '--max-time', '2',
                            'http://127.0.0.1:15047/api/health'], capture_output=True, timeout=6)
    if probe.returncode == 0:
        raise RuntimeError("Disposable test port already occupied")
    approved = voice_fingerprint(); serial = adb('get-serialno')
    logs.mkdir(parents=True, exist_ok=True)
    hashes = {TARGET: hashlib.sha256(apk.read_bytes()).hexdigest(),
              TEST: hashlib.sha256(test_apk.read_bytes()).hexdigest()}
    log = '/data/local/tmp/sora-voice-task-' + uuid4().hex + '.log'
    receipt = {'serial': serial, 'apk_hashes': hashes, 'owned_log': log, 'cleanup_complete': False}
    (logs / 'control_resources.json').write_text(json.dumps(receipt, indent=2)+'\n')
    try:
        adb('install', apk, timeout=120); adb('install', test_apk, timeout=90)
        adb('shell', 'run-as', TARGET, 'mkdir', '-p', 'files')
        adb('shell', 'run-as', TARGET, 'touch', 'files/sora-voice-tasks-test-only')
        adb('shell', 'umask 077; nohup am instrument -w -r -e sora_disposable_voice_tasks 1 '
            '-e class com.miru.companion.VoiceTaskCommandInstrumentedTest '+TEST+
            '/androidx.test.runner.AndroidJUnitRunner > '+log+' 2>&1 < /dev/null &')
        end = time.monotonic()+240
        while time.monotonic() < end:
            try:
                result = subprocess.run(['adb', '-d', 'shell', 'cat', log], capture_output=True, text=True, timeout=8)
            except subprocess.TimeoutExpired:
                time.sleep(.5); continue
            output = result.stdout+result.stderr
            if result.returncode == 0 and ('INSTRUMENTATION_CODE:' in output or 'INSTRUMENTATION_FAILED' in output):
                (logs/'instrumentation.txt').write_text(output)
                if 'OK (1 test)' not in output or 'FAILURES!!!' in output:
                    raise RuntimeError("Physical voice-task route test failed; inspect external log")
                break
            time.sleep(.5)
        else:
            raise RuntimeError("Physical test timed out; inspect cleanup receipt")
        report = json.loads(adb('shell', 'run-as', TARGET, 'cat', 'files/voice-task-report.json'))
        checks = {'real_android_embedded_routes', 'exact_bridge_reply_ids', 'note_saved_and_read',
                  'task_validation_error_preserved', 'natural_reminder_saved',
                  'spoken_note_phrases', 'spoken_timezone_and_relative_reminder', 'ambiguous_note_dictation_not_executed',
                  'note_field_punctuation_supported'}
        checks |= {'spoken_reminder_list_read_cancel','duplicate_reminder_cancellation_refused',
                   'repeated_title_cancel_idempotent','saved_title_asr_punctuation_supported'}
        if (set(report) != checks | {'separate_loopback_port', 'microphone_or_voice_model_used', 'real_owner_data_accessed'}
                or any(report[k] is not True for k in checks) or report['separate_loopback_port'] != 15047
                or report['microphone_or_voice_model_used'] is not False or report['real_owner_data_accessed'] is not False):
            raise RuntimeError("Incomplete synthetic device report")
    finally:
        if adb('get-serialno') != serial:
            raise RuntimeError("Reconnect the same phone for disposable cleanup")
        installed = packages()
        for package in (TEST, TARGET):
            if package not in installed: continue
            location = adb('shell', 'pm', 'path', package).removeprefix('package:')
            if (not re.fullmatch(r'/data/app/[A-Za-z0-9_~/=.+-]+/base\.apk', location)
                    or adb('shell', 'sha256sum', location).split()[0] != hashes[package]):
                raise RuntimeError("Refusing to remove unrecognized test package")
        if TARGET in installed: adb('shell', 'am', 'force-stop', TARGET)
        adb('shell', 'rm', '-f', log)
        for package in (TEST, TARGET):
            if package in installed: adb('uninstall', package, timeout=45)
        receipt['cleanup_complete'] = True
        (logs/'control_resources.json').write_text(json.dumps(receipt, indent=2)+'\n')
    if {TARGET, TEST} & packages() or voice_fingerprint() != approved:
        raise RuntimeError("Test cleanup or approved APK preservation failed")
    return {'ok': True, **report, 'test_packages_removed': True, 'approved_voice_apk_unchanged': True,
            'approved_app_not_stopped': True, 'wifi_or_peer_used': False, 'apk_hashes': hashes}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ('apk', 'test-apk', 'aapt', 'raw-logs', 'output'):
        parser.add_argument('--'+field, type=Path, required=True)
    args=parser.parse_args()
    report=qualify(args.apk, args.test_apk, args.aapt, args.raw_logs)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__': main()
