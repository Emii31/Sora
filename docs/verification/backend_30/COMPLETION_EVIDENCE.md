# Phase 30 completion evidence

Date: 2026-11-30. Starting checkpoint: be5e79bd8dda37313769af910d71391faefadc5a. This completion supersedes the earlier dependency-blocked snapshot without deleting its history.

## Complete Java integration

From miru-mobile/android:

```bash
JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk timeout 360s ./gradlew --no-daemon --max-workers=2 -PsoraLive2d=false :app:compileDebugJavaWithJavac :app:testDebugUnitTest -x :app:extractDebugPythonBuildPackages -x :app:installDebugPythonRequirements -x :app:mergeDebugPythonSources -x :app:generateDebugPythonProxies
```

Exit 0, 3m 10s. All 12 unit tests passed: 2 profile, 8 reminder delivery, 2 capture-service tests. Normal dependency resolution supplied the previously uncached declared artifact; no version edits. Raw log: /mnt/data/Companion/recovery/backend_30/android_build_logs/android_java_completion.txt.

## Full APK and instrumentation builds

The existing isolated interpreter at /mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 reported Python 3.12.16. No voice model or native voice library was changed.

```bash
MIRU_BUILD_PYTHON=/mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk timeout 480s ./gradlew --no-daemon --max-workers=2 -PsoraLive2d=false :app:assembleDebug :app:assembleDebugAndroidTest
```

The preceding cold assembleDebug-only attempt reached native-library merging but timed out (124). The cached command above exited 0 in 3m 52s. APK inspection confirmed libpython3.12.so and reminders/reminders_api/reminders_chat source and bytecode in the packaged application. Main APK size approximately 38 MiB. Build-stage report and unit suite counts: completion_build_results.json. Raw assembly logs retained outside Git in recovery/backend_30/android_build_logs/.

## Physical Motorola qualification

Owner explicitly answered Ready now for the roughly three-minute test. The standard package com.miru.companion and test package com.miru.companion.test were absent before installation; the approved voice app is com.miru.companion.phoneprobe. The harness refuses existing target/test packages, wrong APK identities and an already occupied backend port. Test code requires explicit opt-in plus a marker created only in the fresh package.

The first device run stopped on an instrumentation IllegalAccessError before reminder delivery and removed its temporary apps. Fixed only test-side access with reflection for separate instrumentation/app DEX classloaders. Rebuilt only the test APK:

```bash
MIRU_BUILD_PYTHON=/mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk timeout 300s ./gradlew --offline --no-daemon --max-workers=2 -PsoraLive2d=false :app:assembleDebugAndroidTest
```

Exit 0, 2m 21s. The production APK remained unchanged. Corrected artifacts were copied into the external recovery directory. From the repository root:

```bash
.venv/bin/python scripts/qualify_android_reminders.py --apk /mnt/data/Companion/recovery/backend_30_completion/app-reminder-verification.apk --test-apk /mnt/data/Companion/recovery/backend_30_completion/test-reminder-reflection.apk --aapt /home/imam/Android/Sdk/build-tools/34.0.0/aapt --raw-logs /mnt/data/Companion/recovery/backend_30_completion/device_logs_retry --output docs/verification/backend_30/motorola_reminders.json
```

Exit 0. Two separately selected instrumentation methods each reported OK (1 test): permissionAndDelivery and afterProcessRestartDoesNotRepeat. Between them the harness force-stopped only the disposable target package. The second test checked that its application PID changed. The tests used a real future minute on the phone's clock, the actual embedded Flask/SQLite API, native companion service and Android NotificationManager. No production clock override or model inference.

Verified denied permission left due work scheduled; granting permission delivered the expected background notification and acknowledged it; cancelled work was not posted; the private receipt survived app-process restart; the dismissed delivered reminder did not return and its revision stayed unchanged. Both temporary packages were removed. Approved voice APK fingerprint matched before/after and its private data was never accessed. No ADB forward/reverse transport was created. Sanitized report and APK hashes: motorola_reminders.json. Raw instrumentation output stays outside Git; no authentication values or account dumps published.

## Backend and harness regression

```bash
DATA_DIR=$(mktemp -d /tmp/sora-phase30-completion-tests-XXXXXX) PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_android_reminder_qualification.py tests/test_android_reminder_delivery.py tests/test_reminders.py tests/test_reminders_api.py
```

Exit 0: 40 passed. Evidence: completion_test_results.txt. New tests check refusal of existing app/test packages, wrong package IDs and occupied backend port before installation/device mutations. Existing protocol/API tests retained. Python compilation, CLI help, whitespace, targeted credential checks and append-only history checks passed.

## Limits

The qualifying APK was temporary and removed, not promoted as the owner's daily-use voice app. Final combined app/voice packaging and design remain deferred. This verifies foreground-service operation with a backgrounded UI and recovery after restarting a completed delivery. It does not verify deep Doze/overnight operation, scheduled wake after force-stop/reboot or exact-alarm delivery. Existing 15-second polling and at-least-once/receipt limits remain. No new permission declarations, production visibility changes or voice tuning. Only the disposable app's existing notification permission was toggled.
