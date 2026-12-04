# Phase 53 repair commands and limits

Baseline b4b79b1305f590948c4526b2d1264170d7f188da. Owner explicitly consented to one local retained manual clip. `/mnt/data/Companion/recovery/backend_48_repair/capture_once.py` watched the existing Hold-to-talk output without starting the microphone; only a private owned copy was retained. No external audio upload.

The guarded replay helper `/mnt/data/Companion/recovery/backend_53_repair/replay_private.py` installed only fresh `com.miru.companion`/test APKs, verified input ownership/mode and checksum, replayed the clip through the actual Engine, emitted counts only, and removed its private phone copies/test packages. Baseline used frozen Phase 53 runtime APK; candidate used SORA_WAKE_REPLAY_APK pointing to the frozen repaired runtime. Recording/transcript deletion is verified in private_cleanup.json. The recording no longer exists; rerunning a private replay requires fresh explicit owner consent. Do not read unrelated recordings.

From `/mnt/data/Companion/Miru/miru-mobile/android`:

```bash
MIRU_BUILD_PYTHON=/mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk timeout 360 ./gradlew --offline --no-daemon --max-workers=2 -PsoraLive2d=false -PsoraWakeRuntimeDir=/mnt/data/Companion/recovery/backend_52/artifacts -PsoraWakeModelDir=/home/imam/Projects/openwakeword-train/model/en/vosk-model-small-en-us-0.15 :app:assembleDebug :app:assembleDebugAndroidTest :app:testDebugUnitTest
```

Exit 0, 26 JVM tests passed. Freeze APKs before daily build. From repository root:

```bash
PYTHONPATH=. .venv/bin/python -m scripts.qualify_foreground_wake --apk /mnt/data/Companion/recovery/backend_53_repair/artifacts/runtime-fixed.apk --test-apk /mnt/data/Companion/recovery/backend_53_repair/comparison-test.apk --payload /mnt/data/Companion/recovery/backend_53/cases.tar --aapt /home/imam/Android/Sdk/build-tools/36.0.0/aapt --raw-logs /mnt/data/Companion/recovery/backend_53_repair/synthetic --output docs/verification/backend_53_repair/synthetic_runtime.json
PYTHONPATH=. .venv/bin/python -m pytest tests/test_phone_update_preflight.py -q
```

Exit 0: 13 synthetic wake/confuser cases, command endpoint/silence, denied microphone refusal and 12 updater tests passed. Daily build adds the existing phoneprobe init script and approved-jni property, task assembleDebug; every existing native/model byte must match current Phase 53 APK. No supplemental additions/model replacement allowance needed for this repair.

```bash
python3 scripts/check_history_append_only.py b4b79b1305f590948c4526b2d1264170d7f188da
git diff --check
bash scripts/scan_secrets.sh
```

Live microphone wake/cue/reply acceptance remains pending. No background microphone, all-day battery or speaking-voice change is claimed.

Guarded daily repair promotion (in progress):

```bash
PYTHONPATH=. .venv/bin/python -m scripts.promote_phone_debug_update --candidate /mnt/data/Companion/recovery/backend_53_repair/artifacts/daily-wake-fixed.apk --previous /mnt/data/Companion/recovery/backend_53/artifacts/daily-wake-candidate.apk --private-backup-parent /home/imam/.codex/visualizations/2026/11/06/01a1b234-e07c-7f00-977d-4d2b2c933bfb/sora-private-backups --aapt /home/imam/Android/Sdk/build-tools/36.0.0/aapt --apksigner /home/imam/Android/Sdk/build-tools/36.0.0/apksigner --output docs/verification/backend_53_repair/promotion.json --apply
```

No model replacement or supplemental-library allowance is used: every existing native and model asset must be identical.
