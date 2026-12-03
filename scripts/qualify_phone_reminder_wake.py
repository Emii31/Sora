"""Fresh-app exact-alarm qualification, preserving the owner's voice app."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shlex
import subprocess
import time
from uuid import uuid4
from scripts.qualify_android_reminders import adb, packages, voice_fingerprint, apk_identity, TARGET, TEST


def qualify(apk, test_apk, aapt, logs):
    if apk_identity(aapt, apk) != TARGET or apk_identity(aapt, test_apk) != TEST:
        raise ValueError("Only disposable standard/test packages are accepted")
    if {TARGET, TEST} & packages():
        raise RuntimeError("Existing test app data must not be replaced")
    occupied = subprocess.run(['adb', '-d', 'shell', 'curl', '--silent', '--max-time', '2',
                               'http://127.0.0.1:15049/api/health'], capture_output=True, timeout=6)
    if occupied.returncode == 0:
        raise RuntimeError("Disposable backend port already occupied")
    approved, serial = voice_fingerprint(), adb('get-serialno')
    hashes = {TARGET: hashlib.sha256(apk.read_bytes()).hexdigest(),
              TEST: hashlib.sha256(test_apk.read_bytes()).hexdigest()}
    logs.mkdir(parents=True, exist_ok=True)
    log = '/data/local/tmp/sora-reminder-wake-' + uuid4().hex + '.log'
    receipt = {'owned_log': log, 'apk_hashes': hashes, 'cleanup_complete': False}
    def save_receipt():
        (logs/'control_resources.json').write_text(json.dumps(receipt, indent=2)+'\n')
    def instrument(method):
        adb('shell', 'umask 077; nohup am instrument -w -r -e sora_disposable_wake 1 '
            '-e class com.miru.companion.PhoneReminderWakeInstrumentedTest#'+method+' '+TEST+
            '/androidx.test.runner.AndroidJUnitRunner > '+log+' 2>&1 < /dev/null &')
        end = time.monotonic()+150
        while time.monotonic() < end:
            out = adb('shell', 'cat', log, timeout=8)
            if 'INSTRUMENTATION_CODE:' in out or 'INSTRUMENTATION_FAILED' in out:
                (logs/(method+'.txt')).write_text(out+'\n')
                if 'OK (1 test)' not in out or 'FAILURES!!!' in out:
                    raise RuntimeError('Physical wake test failed: '+method)
                return
            time.sleep(1)
        raise RuntimeError('Physical wake test timed out: '+method)
    save_receipt()
    try:
        adb('install', apk, timeout=120); adb('install', test_apk, timeout=90)
        adb('shell', 'run-as', TARGET, 'mkdir', '-p', 'files')
        adb('shell', 'run-as', TARGET, 'touch', 'files/sora-reminder-wake-test-only')
        adb('shell', 'pm', 'revoke', TARGET, 'android.permission.POST_NOTIFICATIONS')
        adb('shell', 'appops', 'set', TARGET, 'SCHEDULE_EXACT_ALARM', 'deny')
        adb('shell', 'am', 'start', '-n', TARGET+'/com.miru.companion.PhoneReminderWakeTestHostActivity',
            '--ez', 'disposable_wake_test', 'true')
        end = time.monotonic()+100
        permissions_supplied = False
        while time.monotonic() < end:
            result = subprocess.run(['adb', '-d', 'shell', 'run-as', TARGET, 'cat', 'files/wake-test-state.json'],
                                    capture_output=True, text=True, timeout=8)
            try:
                state = json.loads(result.stdout) if result.returncode == 0 else {}
            except json.JSONDecodeError:
                state = {}
            if state.get('setup_failed'):
                raise RuntimeError('Guarded standalone test setup failed')
            if state.get('ready_for_test_permissions') and not permissions_supplied:
                adb('shell', 'pm', 'grant', TARGET, 'android.permission.POST_NOTIFICATIONS')
                adb('shell', 'appops', 'set', TARGET, 'SCHEDULE_EXACT_ALARM', 'allow')
                permissions_supplied = True
            if state.get('permission_refusal_verified') is True and type(state.get('pid')) is int:
                break
            time.sleep(.5)
        else:
            raise RuntimeError('Standalone reminder test did not arm')
        old_pid = str(state['pid'])
        if not old_pid.isdecimal() or adb('shell', 'pidof', TARGET) != old_pid:
            raise RuntimeError('Cannot identify exact disposable process')
        uid_text = adb('shell', 'cmd', 'package', 'list', 'packages', '-U', TARGET)
        uid = re.search(r'^package:'+re.escape(TARGET)+r' uid:(\d+)$', uid_text, re.M)
        if not uid:
            raise RuntimeError('Disposable UID unavailable')
        key = '0|'+TARGET+'|4100|'+state['tag']+'|'+uid.group(1)
        # Ordinary app process death, intentionally NOT Android force-stop.
        adb('shell', 'run-as', TARGET, 'kill', '-9', old_pid)
        print('DISPOSABLE_PROCESS_KILLED; waiting for its own wake alarm', flush=True)
        end = time.monotonic()+180
        actual = False
        while time.monotonic() < end:
            result = subprocess.run(['adb', '-d', 'shell', 'cmd', 'notification', 'get', shlex.quote(key)],
                                    capture_output=True, text=True, timeout=8)
            if result.returncode == 0 and 'Synthetic wake reminder' in result.stdout:
                (logs/'synthetic_notification.txt').write_text(result.stdout)
                actual = True
                break
            time.sleep(2)
        if not actual:
            raise RuntimeError('No actual synthetic notification after cold wake')
        new_pid = adb('shell', 'pidof', TARGET)
        if not new_pid.isdecimal() or new_pid == old_pid:
            raise RuntimeError('Cold process recovery not observed')
        print('COLD_WAKE_NOTIFICATION_VERIFIED', flush=True)
        time.sleep(2)  # Let receipt/ack finish after Android posts the notification.
        instrument('verifyDeliveryPauseAndSessionChange')
        state = json.loads(adb('shell', 'run-as', TARGET, 'cat', 'files/wake-test-state.json'))
        checks = ('permission_refusal_verified', 'delivered_once', 'cancelled_not_posted', 'session_change_disarmed', 'pause_verified')
        if any(state.get(k) is not True for k in checks):
            raise RuntimeError('Incomplete device assertions')
        report = {k: True for k in checks}
    finally:
        if adb('get-serialno') != serial:
            raise RuntimeError('Reconnect the same Motorola for test cleanup')
        installed = packages()
        for name in (TEST, TARGET):
            if name not in installed:
                continue
            location = adb('shell', 'pm', 'path', name).removeprefix('package:')
            if (not re.fullmatch(r'/data/app/[A-Za-z0-9_~/=.+-]+/base\.apk', location)
                    or adb('shell', 'sha256sum', location).split()[0] != hashes[name]):
                raise RuntimeError('Refusing removal of an unrecognized package')
        adb('shell', 'rm', '-f', log)
        for name in (TEST, TARGET):
            if name in installed:
                adb('uninstall', name, timeout=45)
        receipt['cleanup_complete'] = True; save_receipt()
    if {TARGET, TEST} & packages() or voice_fingerprint() != approved:
        raise RuntimeError('Disposable cleanup or approved APK preservation failed')
    return {'ok': True, **report, 'actual_notification_after_ordinary_process_death': True,
            'cold_embedded_runtime_started': True, 'separate_loopback_port': 15049,
            'approved_voice_app_unchanged_and_not_stopped': True,
            'test_packages_removed': True, 'physical_reboot_or_doze_tested': False,
            'owner_permissions_modified': False, 'apk_hashes': hashes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for field in ('apk', 'test-apk', 'aapt', 'raw-logs', 'output'):
        parser.add_argument('--'+field, type=Path, required=True)
    args = parser.parse_args()
    report = qualify(args.apk, args.test_apk, args.aapt, args.raw_logs)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(report, indent=2)+'\n'; args.output.write_text(text); print(text, end='')


if __name__ == '__main__':
    main()
