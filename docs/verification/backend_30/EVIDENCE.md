# Phase 30 verification

Date: 2026-11-30. Starting checkpoint: 1b5d587786b2c4bb84d57be5f643b54bc49ba0a4.

## Publication of pending history

Initial authenticated origin push rejected non-fast-forward. `git fetch origin main` found remote-only 1161191, the owner's README deletion. `git merge --no-edit origin/main` preserved it and all local commits as 1b5d587. Normal origin-only push exited 0; live `git ls-remote origin refs/heads/main` matched local HEAD 1b5d587786b2c4bb84d57be5f643b54bc49ba0a4. No force push, upstream activity, credential file or Git credential config.

## Selected regression

```bash
DATA_DIR=$(mktemp -d /tmp/sora-phase30-regression-XXXXXX) PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_android_reminder_delivery.py tests/test_reminders.py tests/test_reminders_api.py tests/test_notes_chat.py tests/test_android_embedded_shell.py tests/test_mobile_notification_memory_ui.py tests/test_replica_enrollment_api.py > docs/verification/backend_30/test_results.txt 2>&1
```

Exit 0: 67 passed. `test_android_reminder_delivery.py` compiles the actual Java delivery policy and test source with the existing Gradle distribution's JUnit/Hamcrest jars, then executes JUnitCore. It does not mock Java classes or need an APK. Direct JUnit rerun: 8/8 passed; java_test_results.txt. Cases cover post/persist/ack ordering, permission denial, stopped session, post/storage failure, lost acknowledgement with receipt reuse after consumer restart, account-switch interruption and loopback-origin restrictions. Permission behavior here is a test double, not physical Android permission-dialog verification.

## Actual Android SDK type check

JDK 21 `javac -cp /home/imam/Android/Sdk/platforms/android-35/android.jar -d TEMP_OUTPUT` compiled these actual sources:

- miru-mobile/android/app/src/main/java/com/miru/companion/ReminderDelivery.java
- miru-mobile/android/app/src/main/java/com/miru/companion/SoraReminderClient.java
- miru-mobile/android/app/src/main/java/com/miru/companion/MiruProfileStore.java

Exit 0; non-fatal deprecated compatibility API notes. No mock Android classes or R/MainActivity stubs. Output was temporary. sdk_compile_results.txt records this result; this is not APK/device verification.

## Android build preparation and Java integration check

First offline Gradle inspection failed due to uncached declared plugins. Normal dependency resolution found missing generated Cordova variables. After backing up tracked Android inputs:

```bash
# From miru-mobile:
npm ci --ignore-scripts --no-audit --no-fund
npx --no-install cap sync android
```

Both exit 0. Exact lockfile versions retained; tracked generated files unchanged. No installed APK or voice library/model changed. The next offline task-graph inspection succeeded.

From miru-mobile/android:

```bash
JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk timeout 240s ./gradlew --no-daemon --max-workers=2 -PsoraLive2d=false :app:compileDebugJavaWithJavac :app:testDebugUnitTest -x :app:extractDebugPythonBuildPackages -x :app:installDebugPythonRequirements -x :app:mergeDebugPythonSources -x :app:generateDebugPythonProxies
```

Canonical result: android_build_results.txt; raw logs retained outside Git at /mnt/data/Companion/recovery/backend_30/android_build_logs/. Python requirements/sources/proxy packaging deliberately excluded: this tests the native Java integration without replacing or repackaging the approved voice setup. It is not an assemble/install test. Final result recorded in the phase document.

## Boundaries

ADB confirmed the Motorola was connected; no app was installed, launched or force-stopped and no notifications were posted on the phone. Physical display, permission UI, service/background behavior and actual late/dismissed notifications remain pending. No voice tuning, exact alarms, reboot receiver, new Android service, app redesign, model download or production account mutation. Whitespace, targeted credential checks and append-only history checked before checkpoint.

## Final integration-build outcome

The first build was bounded to 240 seconds and exited 124 while compiling/resolving the existing Capacitor modules. One cached retry used the same command with `--offline` and `timeout 180s`; it exited 1 because existing capacitor-push-notifications transitive Firebase/Kotlin dependencies were not cached (including kotlinx-coroutines-play-services 1.6.4). No further retries or unrelated plugin removal.

Status: native implementation and focused Java/SDK tests verified; complete app Java integration, APK packaging and physical delivery remain unverified. Raw build logs are retained externally; android_build_results.txt preserves the sanitized outcome.
