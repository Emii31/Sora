# Phase 49 qualification commands

Run from `/mnt/data/Companion/Miru` unless noted. Commands use the existing isolated tools; no system package changes.

```bash
PYTHONPATH=. .venv/bin/python -m pytest tests/test_reminders.py tests/test_reminders_api.py tests/test_spoken_tasks.py tests/test_voice_task_commands.py tests/test_phone_update_preflight.py tests/test_android_reminder_qualification.py tests/test_phone_voice_task_qualification.py -q
```

Exit 0: 87 passed. See tests_final.txt. Android build, from `/mnt/data/Companion/Miru/miru-mobile/android`:

```bash
MIRU_BUILD_PYTHON=/mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk timeout 360 ./gradlew --offline --no-daemon --max-workers=2 -PsoraLive2d=false -PsoraEmbeddedPort=15049 :app:assembleDebug :app:assembleDebugAndroidTest :app:testDebugUnitTest
```

Exit 0: 26 JVM tests passed. Frozen APKs were used for the physical test:

```bash
PYTHONPATH=. .venv/bin/python -m scripts.qualify_phone_reminder_wake --apk /mnt/data/Companion/recovery/backend_49/artifacts/wake-app-final.apk --test-apk /mnt/data/Companion/recovery/backend_49/artifacts/wake-test-final.apk --aapt /home/imam/Android/Sdk/build-tools/36.0.0/aapt --raw-logs /mnt/data/Companion/recovery/backend_49/device-final --output docs/verification/backend_49/motorola_wake.json
```

Exit 0: actual cold-wake notification and delivery/cancel/pause/session assertions passed; disposable apps removed. Production-port daily candidate build (Android directory):

```bash
MIRU_BUILD_PYTHON=/mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk timeout 360 ./gradlew --offline --no-daemon --max-workers=2 --init-script /mnt/data/Companion/recovery/backend_46/phoneprobe.init.gradle -PsoraLive2d=false -PsoraDebugVoiceLibs=/mnt/data/Companion/recovery/backend_46/approved-jni :app:assembleDebug
```

Exit 0. Guarded update command, run only with the reviewed previous installed APK and private backup destination:

```bash
PYTHONPATH=. .venv/bin/python -m scripts.promote_phone_debug_update --candidate /mnt/data/Companion/recovery/backend_49/artifacts/daily-reminders-candidate.apk --previous /mnt/data/Companion/recovery/backend_48_repair/artifacts/punctuation-repair-candidate.apk --private-backup-parent /home/imam/.codex/visualizations/2026/11/06/01a1b234-e07c-7f00-977d-4d2b2c933bfb/sora-private-backups --aapt /home/imam/Android/Sdk/build-tools/36.0.0/aapt --apksigner /home/imam/Android/Sdk/build-tools/36.0.0/apksigner --output docs/verification/backend_49/promotion.json --apply
```

First attempt stopped at device identification when USB disconnected, before installation/data changes. Owner reconnected; guarded retry exited 0, as recorded in promotion.json. This command intentionally refuses now that the installed APK no longer matches the previous artifact. Do not bypass that guard or uninstall the daily app.

```bash
python3 scripts/check_history_append_only.py 135bb28ff23b758ed1ae094e52d3d4050758a342
git diff --check
bash scripts/scan_secrets.sh
```

All passed before finalization; repeat the history/staged whitespace check immediately before commit. Raw scanner matches were neither printed nor saved. Publish only the reviewed checkpoint to origin/main.
