"""Qualify reminders in a fresh Android test package; preserve the approved voice app."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

TARGET = "com.miru.companion"
TEST = TARGET + ".test"
VOICE = TARGET + ".phoneprobe"
CLASS = "com.miru.companion.ReminderNotificationInstrumentedTest"
CHECKS = {"actual_notification_seen", "permission_denial_kept_work_pending", "cancelled_not_posted",
          "receipt_saved", "background_service_delivery", "no_repeat_after_app_process_restart"}


def adb(*args, timeout=30):
    result = subprocess.run(["adb", "-d", *map(str, args)], capture_output=True, text=True, timeout=timeout)
    if result.returncode:
        raise RuntimeError("Device operation failed: " + str(args[0]))
    return result.stdout.strip()


def packages():
    return {line.removeprefix("package:") for line in adb("shell", "pm", "list", "packages", TARGET).splitlines()}


def voice_fingerprint():
    path = adb("shell", "pm", "path", VOICE).removeprefix("package:")
    if not re.fullmatch(r"/data/app/[A-Za-z0-9_~/=.+-]+/base\.apk", path):
        raise RuntimeError("Approved voice package could not be identified")
    checksum = adb("shell", "sha256sum", path).split()[0]
    if not re.fullmatch(r"[0-9a-f]{64}", checksum):
        raise RuntimeError("Voice package fingerprint unavailable")
    return checksum


def apk_identity(aapt, path):
    result = subprocess.run([str(aapt), "dump", "badging", str(path)], check=True,
                            capture_output=True, text=True, timeout=20)
    match = re.search(r"^package: name='([^']+)'", result.stdout, re.M)
    return match.group(1) if match else None


def qualify(apk, test_apk, aapt, raw_logs):
    if apk_identity(aapt, apk) != TARGET or apk_identity(aapt, test_apk) != TEST:
        raise RuntimeError("Use only the standard-package disposable app and matching test APK")
    before = packages()
    if TARGET in before or TEST in before:
        raise RuntimeError("Refusing to replace an existing standard/test app or its data")
    voice_before = voice_fingerprint()
    # An occupied port may belong to the approved app. Never stop it for this test.
    occupied = subprocess.run(["adb", "-d", "shell", "curl", "--silent", "--max-time", "2",
                               "http://127.0.0.1:5001/api/health"], capture_output=True, timeout=6)
    if occupied.returncode == 0:
        raise RuntimeError("The phone backend port is already occupied; do not interrupt its owner")
    raw_logs.mkdir(parents=True, exist_ok=True)
    try:
        adb("install", apk, timeout=120)
        adb("install", test_apk, timeout=90)
        adb("shell", "run-as", TARGET, "mkdir", "-p", "files")
        adb("shell", "run-as", TARGET, "touch", "files/sora-reminder-test-only")
        adb("shell", "pm", "revoke", TARGET, "android.permission.POST_NOTIFICATIONS")
        for method in ("permissionAndDelivery", "afterProcessRestartDoesNotRepeat"):
            if method.startswith("after"):
                adb("shell", "am", "force-stop", TARGET)
            result = subprocess.run(["adb", "-d", "shell", "am", "instrument", "-w", "-r",
                "-e", "sora_disposable_reminder_test", "1", "-e", "class", CLASS + "#" + method,
                TEST + "/androidx.test.runner.AndroidJUnitRunner"], capture_output=True, text=True, timeout=240)
            output = result.stdout + result.stderr
            (raw_logs / (method + ".txt")).write_text(output)
            if result.returncode or "OK (1 test)" not in output or "FAILURES!!!" in output:
                raise RuntimeError("Android reminder case failed: " + method)
        report = json.loads(adb("shell", "run-as", TARGET, "cat", "files/reminder-qualification.json"))
        if set(report) != CHECKS or any(value is not True for value in report.values()):
            raise RuntimeError("Physical-device evidence is incomplete")
    finally:
        installed = packages()
        for name in (TEST, TARGET):
            if name in installed:
                adb("uninstall", name, timeout=45)
    if TARGET in packages() or TEST in packages():
        raise RuntimeError("Temporary test package cleanup incomplete")
    if voice_fingerprint() != voice_before:
        raise RuntimeError("Approved voice package changed during qualification")
    return {"ok": True, "physical_android": True, **report, "test_packages_removed": True,
            "approved_voice_apk_unchanged": True, "approved_voice_data_accessed": False,
            "adb_forward_or_reverse_created": False,
            "app_apk_sha256": hashlib.sha256(apk.read_bytes()).hexdigest(),
            "test_apk_sha256": hashlib.sha256(test_apk.read_bytes()).hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apk", type=Path, required=True)
    parser.add_argument("--test-apk", type=Path, required=True)
    parser.add_argument("--aapt", type=Path, required=True)
    parser.add_argument("--raw-logs", type=Path, required=True, help="External recovery directory, never committed")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = qualify(args.apk, args.test_apk, args.aapt, args.raw_logs)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(report, indent=2) + "\n"
    args.output.write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
