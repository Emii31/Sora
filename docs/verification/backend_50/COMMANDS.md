# Phase 50 commands and outcomes

From `/mnt/data/Companion/Miru`:

```bash
PYTHONPATH=. .venv/bin/python -m pytest tests/test_spoken_phone_tasks.py tests/test_voice_task_commands.py tests/test_named_phone_commands.py tests/test_local_phone_actions.py tests/test_local_phone_actions_api.py tests/test_spoken_tasks.py tests/test_reminders_api.py -q
```

Exit 0: 108 passed. One earlier new-test whitespace failure was fixed; failed synthetic logs retained only in external recovery.

From `/mnt/data/Companion/Miru/miru-mobile/android`:

```bash
MIRU_BUILD_PYTHON=/mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk timeout 360 ./gradlew --offline --no-daemon --max-workers=2 -PsoraLive2d=false -PsoraEmbeddedPort=15050 :app:assembleDebug :app:assembleDebugAndroidTest :app:testDebugUnitTest
```

Exit 0: 26 Android JVM tests. APKs frozen before daily build. Physical qualification from repository root:

```bash
PYTHONPATH=. .venv/bin/python -m scripts.qualify_voice_phone_requests --apk /mnt/data/Companion/recovery/backend_50/artifacts/requests-app.apk --test-apk /mnt/data/Companion/recovery/backend_50/artifacts/requests-test.apk --aapt /home/imam/Android/Sdk/build-tools/36.0.0/aapt --raw-logs /mnt/data/Companion/recovery/backend_50/device --output docs/verification/backend_50/motorola_requests.json
```

Exit 0: real embedded voice-to-review/cancel/intercepted dialer/SMS flows, selected-contact intro cancelled before picker, session invalidation and test cleanup passed. No real communication/contact/microphone/model access. Daily build from Android directory:

```bash
MIRU_BUILD_PYTHON=/mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk timeout 360 ./gradlew --offline --no-daemon --max-workers=2 --init-script /mnt/data/Companion/recovery/backend_46/phoneprobe.init.gradle -PsoraLive2d=false -PsoraDebugVoiceLibs=/mnt/data/Companion/recovery/backend_46/approved-jni :app:assembleDebug
```

Exit 0. Guarded promotion from repository root, only against the reviewed previous installed APK:

```bash
PYTHONPATH=. .venv/bin/python -m scripts.promote_phone_debug_update --candidate /mnt/data/Companion/recovery/backend_50/artifacts/daily-requests-candidate.apk --previous /mnt/data/Companion/recovery/backend_49/artifacts/daily-reminders-candidate.apk --private-backup-parent /home/imam/.codex/visualizations/2026/11/06/01a1b234-e07c-7f00-977d-4d2b2c933bfb/sora-private-backups --aapt /home/imam/Android/Sdk/build-tools/36.0.0/aapt --apksigner /home/imam/Android/Sdk/build-tools/36.0.0/apksigner --output docs/verification/backend_50/promotion.json --apply
```

Initial pre-install readiness refusal while phone in use; owner made phone available and guarded retry exited 0. See promotion.json and reminders_preserved.json. The installed APK now differs from the previous artifact, so this same command intentionally refuses; never bypass that guard, uninstall or clear the daily app.

```bash
python3 scripts/check_history_append_only.py 57ab316761b13cef987778cd2b4148dbc52791de
git diff --check
bash scripts/scan_secrets.sh
```

All passed during qualification. History and staged whitespace checks must also pass immediately before commit. No source/runtime secrets or raw owner content belong in evidence. Push reviewed commits only to origin/main.
