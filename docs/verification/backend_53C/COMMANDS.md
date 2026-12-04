# Phase 53C qualification and pending deployment

Baseline 4e5a88c50b0d615abcd24ae39bddbe94f3c20832. From Android directory:

```bash
MIRU_BUILD_PYTHON=/mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk timeout 360 ./gradlew --offline --no-daemon --max-workers=2 -PsoraLive2d=false -PsoraWakeRuntimeDir=/mnt/data/Companion/recovery/backend_52/artifacts -PsoraWakeModelDir=/home/imam/Projects/openwakeword-train/model/en/vosk-model-small-en-us-0.15 -PsoraOnnxWakeRuntimeDir=/mnt/data/Companion/recovery/backend_53_custom/artifacts :app:assembleDebug :app:assembleDebugAndroidTest :app:testDebugUnitTest
```

Exit 0; 26 JVM tests passed. Freeze standard APKs before daily build. From repository root:

```bash
PYTHONPATH=. .venv/bin/python -m scripts.qualify_onnx_wake --adapter --apk /mnt/data/Companion/recovery/backend_53C/artifacts/custom-app.apk --test-apk /mnt/data/Companion/recovery/backend_53C/artifacts/custom-test.apk --payload /mnt/data/Companion/recovery/backend_53_custom/payload.tar --aapt /home/imam/Android/Sdk/build-tools/36.0.0/aapt --raw-logs /mnt/data/Companion/recovery/backend_53C/adapter-device --output docs/verification/backend_53C/custom_adapter.json
PYTHONPATH=. .venv/bin/python -m scripts.qualify_foreground_wake --apk /mnt/data/Companion/recovery/backend_53C/artifacts/custom-app.apk --test-apk /mnt/data/Companion/recovery/backend_53C/artifacts/custom-test.apk --payload /mnt/data/Companion/recovery/backend_53/cases.tar --aapt /home/imam/Android/Sdk/build-tools/36.0.0/aapt --raw-logs /mnt/data/Companion/recovery/backend_53C/parent-device --output docs/verification/backend_53C/parent_capture_guards.json
PYTHONPATH=. .venv/bin/python -m pytest tests/test_phone_update_preflight.py -q
```

All exit 0. Adapter golden threshold/latch/reset/scope/checksum contract passed, including documented near-phrase activation at the preserved .3 setting. Parent denied-microphone/endpoint guard passed. No microphone, personal recording or approved speaking/utterance model used in synthetic qualification; temporary apps removed. 20 updater tests passed.

Daily build adds existing phoneprobe init script and approved-jni property to the same runtime flags; task assembleDebug. Daily preflight passed all 30 existing native and voice/old-wake assets and same signer. Independently applying NDK 27.3 llvm-strip --strip-unneeded to pinned official ORT libraries reproduced the added pair hashes. Candidate 443f2556abf84ad0de9598de692ab8283dfcf69f0bd2e029562b071169f35bf9. No installation yet.

Only after owner leaves the approved voice screen available, guarded deployment from repository root:

```bash
PYTHONPATH=. .venv/bin/python -m scripts.promote_phone_debug_update --candidate /mnt/data/Companion/recovery/backend_53C/artifacts/daily-custom-wake.apk --previous /mnt/data/Companion/recovery/backend_53/artifacts/daily-wake-candidate.apk --private-backup-parent /home/imam/.codex/visualizations/2026/11/06/01a1b234-e07c-7f00-977d-4d2b2c933bfb/sora-private-backups --aapt /home/imam/Android/Sdk/build-tools/36.0.0/aapt --apksigner /home/imam/Android/Sdk/build-tools/36.0.0/apksigner --allow-custom-wake-additions docs/verification/backend_53C/reviewed_custom_additions.json --output docs/verification/backend_53C/promotion.json --apply > /mnt/data/Companion/recovery/backend_53C/promotion.log 2>&1
```

Requires unchanged installed 9ff79290 artifact, explicit reviewed custom addition hashes, normal foreground lifecycle/native-worker exit, exact-UID process shutdown and verified owner-only full data backup. Same graceful shutdown is used before normal warmup restart. Do not assume the older uninstalled f0e440 repair candidate is current. Capture tool output durably; do not weaken any checksum if backup fails. After deployment verify reminder opt-in/service and that custom wake remains off before owner Enable. Then request one real wake/question/same-voice reply.

```bash
python3 scripts/check_history_append_only.py 4e5a88c50b0d615abcd24ae39bddbe94f3c20832
git diff --check
bash scripts/scan_secrets.sh
```

All preliminary checks passed; repeat history/staged checks immediately before origin-only checkpoint. Deployment/owner full reply acceptance pending.

Deployment outcome (2026-12-04): command exited 0 after actual graceful worker shutdown, verified private backup, unchanged data immediately after install, matching account snapshots, and normal warmup restart. Installed hash independently confirmed. Owner then enabled and accepted wake/question/spoken reply. Reminder preferences matched the pre-update archive exactly and were already paused. Optional fixed event read could not run after phone disconnected; no counts inferred. Singing request produced speech because no singing path exists; separate capability recorded. See promotion.json, post_update_defaults.json, reminder_before_after.json and owner_live_acceptance.json. Do not rerun the original command against the obsolete previous APK.
