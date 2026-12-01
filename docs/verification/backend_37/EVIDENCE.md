# Phase 37 build and qualification evidence

2026-12-02. Starting checkpoint aa8d30cc8c0f6271ab140cfac06fa48afe3c82a7. Native code, full build and physical non-sending qualification are verified.

## Android build

From miru-mobile/android:

```bash
JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk timeout 300 ./gradlew --offline --no-daemon --max-workers=2 -PsoraLive2d=false :app:compileDebugJavaWithJavac :app:testDebugUnitTest -x :app:extractDebugPythonBuildPackages -x :app:installDebugPythonRequirements -x :app:mergeDebugPythonSources -x :app:generateDebugPythonProxies
MIRU_BUILD_PYTHON=/mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk timeout 480 ./gradlew --offline --no-daemon --max-workers=2 -PsoraLive2d=false :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest
```

Both exit 0. Initial Java build: 2m 7s. Final APK/instrumentation build: 2m 36s; 15 unit tests, no failures/errors. Includes three PhoneActionPolicy tests plus all existing profile/reminder/capture-service tests. APK inspection confirmed the new Python backend modules and absence of CALL_PHONE/SEND_SMS permissions. Frozen artifacts/raw build logs are outside Git under /mnt/data/Companion/recovery/backend_37; sanitized suite counts/artifact hashes are build_results.json.

## Backend and harness

```bash
# Fresh temporary DATA_DIR, PYTHONPATH=.
.venv/bin/python -m pytest -q tests/test_android_phone_action_qualification.py tests/test_local_phone_actions.py tests/test_local_phone_actions_api.py tests/test_phone_drafts.py tests/test_android_reminder_qualification.py tests/test_skill_agent.py tests/test_reminders_api.py
```

Exit 0: 79 passed (test_results.txt). Safeguards refuse existing app/test packages, incorrect APK identity and an occupied phone backend before installation or disruption. Syntax/help, secret, whitespace and history checks passed.

## Physical Motorola qualification

The owner answered Ready now for the foreground test. The standard and instrumentation packages were absent before installation, and port 5001 was unoccupied. The harness installed only fresh disposable packages with explicit opt-in/marker. Both selected instrumentation methods reported OK (1 test), exit 0: reviewCancelAndInterceptHandoffs (65.019s) and afterRestartReleasedRequestDoesNotReappear. It verified actual native notices/review, denial retention, exact Unicode SMS/number, cancellation, stale notice blocking, invalidation after profile change and persisted released state/no repost after app-process restart. Outgoing ACTION_DIAL and ACTION_SENDTO launches were intercepted by Instrumentation, not sent to the real dialer/SMS app. No call or message was sent. Both temporary packages were removed; the approved voice APK hash matched and its private data was not accessed. No ADB forwarding/reversing was created. Canonical report: motorola_phone_actions.json. This does not qualify real external app rendering, overnight/Doze/reboot wake or deployment into the approved daily voice app.

```bash
PYTHONPATH=. .venv/bin/python scripts/qualify_android_phone_actions.py --apk /mnt/data/Companion/recovery/backend_37/artifacts/app-phone-actions.apk --test-apk /mnt/data/Companion/recovery/backend_37/artifacts/test-phone-actions.apk --aapt /home/imam/Android/Sdk/build-tools/34.0.0/aapt --raw-logs /mnt/data/Companion/recovery/backend_37/device_logs --output docs/verification/backend_37/motorola_phone_actions.json
```

Platform references: [Android common dialer/SMS intents](https://developer.android.com/guide/components/intents-common), [notification Activity navigation](https://developer.android.com/develop/ui/views/notifications/navigation). The implementation uses fixed ACTION_DIAL/tel and ACTION_SENDTO/smsto handoffs plus sms_body, with a non-exported review Activity reached through immutable notification PendingIntents.
