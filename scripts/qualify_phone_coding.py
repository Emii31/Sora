"""Real phone coding/model qualification in a marker-guarded disposable account."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time
import zipfile
from uuid import uuid4
from scripts.qualify_android_reminders import adb, packages, voice_fingerprint, apk_identity, TARGET, TEST, VOICE


def daily_snapshot():
    # An absent daily app is valid for a disposable test, never an invitation to
    # restore/install it. Preserve both presence and the exact APK when present.
    return voice_fingerprint() if VOICE in packages() else None


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def qualify(apk, test_apk, model, aapt, logs):
    if apk_identity(aapt, apk) != TARGET or apk_identity(aapt, test_apk) != TEST:
        raise ValueError('Use only disposable standard-package APKs')
    if {TARGET, TEST} & packages():
        raise RuntimeError('Existing app/test data must not be replaced')
    probe = subprocess.run(['adb', '-d', 'shell', 'curl', '--silent', '--max-time', '2', 'http://127.0.0.1:15062/api/health'], capture_output=True, timeout=6)
    if probe.returncode == 0:
        raise RuntimeError('Coding test port is occupied; its owner must not be stopped')
    if not model.is_file() or model.stat().st_size > 2 * 1024**3:
        raise ValueError('Supply the cached public local text model, up to 2 GB')
    fingerprint = daily_snapshot();serial = adb('get-serialno')
    hashes = {TARGET: digest(apk), TEST: digest(test_apk)}
    model_hash = digest(model)
    with zipfile.ZipFile(apk) as archive:
        expected = json.loads(archive.read('assets/debug-voice-models.json'))['qwen.gguf']
    if model_hash != expected['sha256'] or model.stat().st_size != expected['size']:
        raise ValueError('Coding qualification must reuse the exact approved public text model')
    disk = adb('shell', 'df', '-k', '/data').splitlines()[-1].split()
    if len(disk) < 6 or not disk[3].isdigit() or int(disk[3]) * 1024 < 2 * model.stat().st_size + 512 * 1024**2:
        raise RuntimeError('Insufficient verified device space for isolated coding qualification')
    marker = uuid4().hex
    weight = '/data/local/tmp/sora-code-' + marker + '.gguf'
    log = '/data/local/tmp/sora-code-' + marker + '.log'
    logs.mkdir(parents=True, exist_ok=True)
    receipt = {'serial': serial, 'apk_hashes': hashes, 'model_sha256': model_hash, 'owned_model': weight, 'owned_log': log, 'cleanup_complete': False}
    def save():
        (logs/'control_resources.json').write_text(json.dumps(receipt, indent=2)+'\n')
    save()
    try:
        adb('install', apk, timeout=120);adb('install', test_apk, timeout=90)
        adb('shell', 'run-as', TARGET, 'mkdir', '-p', 'files/debug-voice')
        adb('shell', 'run-as', TARGET, 'touch', 'files/sora-code-test-only')
        adb('push', model, weight, timeout=300)
        if adb('shell', 'sha256sum', weight).split()[0] != model_hash:
            raise RuntimeError('Public model transfer checksum mismatch')
        adb('exec-out', 'run-as', TARGET, 'cp', weight, 'files/debug-voice/qwen.gguf', timeout=90)
        if adb('exec-out', 'run-as', TARGET, 'sha256sum', 'files/debug-voice/qwen.gguf').split()[0] != model_hash:
            raise RuntimeError('Disposable coding model checksum mismatch')
        adb('shell', 'rm', '-f', weight)
        for index, method in enumerate(('generateTestRepairAndRollback', 'activeCodeSurvivesProcessRestart')):
            if index:
                adb('shell', 'am', 'force-stop', TARGET)
            adb('shell', 'rm', '-f', log)
            adb('shell', 'umask 077; nohup am instrument -w -r -e sora_disposable_coding 1 '
                '-e class com.miru.companion.PhoneCodingInstrumentedTest#'+method+' '+TEST+
                '/androidx.test.runner.AndroidJUnitRunner > '+log+' 2>&1 < /dev/null &')
            end = time.monotonic() + 720
            while time.monotonic() < end:
                result = subprocess.run(['adb', '-d', 'shell', 'cat', log], capture_output=True, text=True, timeout=10)
                text = result.stdout + result.stderr
                if 'INSTRUMENTATION_CODE:' in text or 'INSTRUMENTATION_FAILED' in text:
                    (logs/(method+'.txt')).write_text(text)
                    if result.returncode or 'OK (1 test)' not in text or 'FAILURES' in text:
                        raise RuntimeError('Phone coding qualification failed: ' + method)
                    break
                time.sleep(.5)
            else:
                raise RuntimeError('Phone coding qualification timed out')
        report = json.loads(adb('exec-out', 'run-as', TARGET, 'cat', 'files/coding-report.json'))
        checks = {'real_model_generation_passed', 'independent_holdout_input_passed', 'deliberately_faulty_candidate_injected',
            'model_repaired_after_host_test_failure', 'previous_regressions_retained', 'failed_improvement_kept_working_version',
            'tested_rollback_passed', 'old_and_new_source_retained', 'isolated_js_execution', 'no_network_or_host_api_bridge',
            'fresh_global_state_per_run', 'runaway_code_terminated_and_recovered', 'actual_process_restart_persistence',
            'natural_coding_job_ack_persisted','pending_coding_request_deduplicated',
            'real_model_planned_and_wrote_natural_request','learned_text_skill_executed','voice_rollback_restored_previous_active'}
        if not all(report.get(key) is True for key in checks) or any(report.get(key) is not False for key in ('real_owner_data_accessed', 'microphone_used', 'speaker_used')):
            raise RuntimeError('Incomplete phone coding report')
    finally:
        if adb('get-serialno') != serial:
            raise RuntimeError('Reconnect the same phone for controlled coding-test cleanup')
        installed = packages()
        for package in (TEST, TARGET):
            if package in installed:
                path = adb('shell', 'pm', 'path', package).removeprefix('package:')
                if not re.fullmatch(r'/data/app/[A-Za-z0-9_~/=.+-]+/base\.apk', path) or adb('shell', 'sha256sum', path).split()[0] != hashes[package]:
                    raise RuntimeError('Refusing to remove an unrecognized package')
        if TARGET in installed:
            adb('shell', 'am', 'force-stop', TARGET)
        adb('shell', 'rm', '-f', log, weight)
        for package in (TEST, TARGET):
            if package in installed:
                adb('uninstall', package, timeout=45)
        receipt['cleanup_complete'] = True;save()
    if {TARGET, TEST} & packages() or daily_snapshot() != fingerprint:
        raise RuntimeError('Coding cleanup or daily APK preservation failed')
    return {'ok': True, **report, 'disposable_apps_removed': True, 'public_staged_model_removed': True,
            'daily_app_present_before_test': fingerprint is not None,
            'daily_app_state_unchanged': True, 'approved_app_not_stopped': True, 'apk_hashes': hashes, 'model_sha256': model_hash}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ('apk', 'test-apk', 'model', 'aapt', 'raw-logs', 'output'):
        parser.add_argument('--'+field, type=Path, required=True)
    args = parser.parse_args()
    report = qualify(args.apk, args.test_apk, args.model, args.aapt, args.raw_logs)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))
