"""Qualify the real foreground decoder in fresh disposable APKs without microphone access."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import time
from uuid import uuid4
from scripts.qualify_android_reminders import adb, packages, voice_fingerprint, apk_identity, TARGET, TEST


def qualify(apk, test_apk, payload, aapt, logs):
    if apk_identity(aapt, apk) != TARGET or apk_identity(aapt, test_apk) != TEST:
        raise ValueError('Only disposable standard/test APKs allowed')
    if {TARGET, TEST} & packages():
        raise RuntimeError('Existing test packages must not be overwritten')
    before, serial = voice_fingerprint(), adb('get-serialno')
    hashes = {TARGET: hashlib.sha256(apk.read_bytes()).hexdigest(), TEST: hashlib.sha256(test_apk.read_bytes()).hexdigest()}
    logs.mkdir(parents=True, exist_ok=True)
    log = '/data/local/tmp/sora-foreground-wake-' + uuid4().hex + '.log'
    receipt = {'apk_hashes': hashes, 'cleanup_complete': False, 'owned_log': log}
    def save():
        (logs / 'control_resources.json').write_text(json.dumps(receipt, indent=2) + '\n')
    save()
    try:
        adb('install', apk, timeout=120)
        adb('install', test_apk, timeout=90)
        adb('shell', 'run-as', TARGET, 'mkdir', '-p', 'files/wake-probe')
        with payload.open('rb') as stream:
            result = subprocess.run(['adb', '-d', 'exec-in', 'run-as', TARGET, 'tar', '-xf', '-', '-C', 'files/wake-probe'], stdin=stream, capture_output=True, timeout=120)
        if result.returncode:
            raise RuntimeError('Synthetic fixture transfer failed')
        adb('shell', 'run-as', TARGET, 'touch', 'files/sora-wake-runtime-test-only')
        adb('shell', 'umask 077; nohup am instrument -w -r -e sora_disposable_wake_runtime 1 '
            '-e class com.miru.companion.ForegroundWakeRuntimeInstrumentedTest ' + TEST +
            '/androidx.test.runner.AndroidJUnitRunner > ' + log + ' 2>&1 < /dev/null &')
        end = time.monotonic() + 180
        while time.monotonic() < end:
            output = adb('shell', 'cat', log, timeout=10)
            if 'INSTRUMENTATION_CODE:' in output or 'INSTRUMENTATION_FAILED' in output:
                (logs / 'instrumentation.txt').write_text(output + '\n')
                if 'OK (1 test)' not in output or 'FAILURES!!!' in output:
                    raise RuntimeError('Runtime qualification failed; inspect bounded test log')
                break
            time.sleep(.5)
        else:
            raise RuntimeError('Runtime qualification timed out')
        report = json.loads(adb('shell', 'run-as', TARGET, 'cat', 'files/wake-runtime-report.json'))
        for key in ('all_expected_results_matched', 'command_endpoint_and_silence_verified', 'disabled_extraction_refused', 'denied_microphone_driver_refused'):
            if report.get(key) is not True:
                raise RuntimeError('Runtime correctness gate failed')
        if report.get('real_audio_recorded') is not False or report.get('microphone_permission_granted') is not False:
            raise RuntimeError('No-microphone scope failed')
    finally:
        if adb('get-serialno') != serial:
            raise RuntimeError('Reconnect same phone for cleanup')
        installed = packages()
        for name in (TEST, TARGET):
            if name not in installed:
                continue
            location = adb('shell', 'pm', 'path', name).removeprefix('package:')
            if not re.fullmatch(r'/data/app/[A-Za-z0-9_~/=.+-]+/base\.apk', location) or adb('shell', 'sha256sum', location).split()[0] != hashes[name]:
                raise RuntimeError('Unknown test APK; not removing')
        adb('shell', 'rm', '-f', log)
        for name in (TEST, TARGET):
            if name in installed:
                adb('uninstall', name, timeout=45)
        receipt['cleanup_complete'] = True
        save()
    if {TARGET, TEST} & packages() or voice_fingerprint() != before:
        raise RuntimeError('Cleanup or daily APK preservation failed')
    return {'ok': True, **report, 'daily_apk_unchanged_and_not_stopped': True, 'test_packages_removed': True, 'apk_hashes': hashes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('apk', 'test-apk', 'payload', 'aapt', 'raw-logs', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    result = qualify(args.apk, args.test_apk, args.payload, args.aapt, args.raw_logs)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
