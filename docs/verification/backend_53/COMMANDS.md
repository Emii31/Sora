# Phase 53 qualification commands

From `/mnt/data/Companion/Miru`:

```bash
PYTHONPATH=. .venv/bin/python -m pytest tests/test_phone_update_preflight.py -q
.venv/bin/python -m py_compile scripts/qualify_foreground_wake.py scripts/promote_phone_debug_update.py
```

Exit 0; 12 preflight tests passed. From `/mnt/data/Companion/Miru/miru-mobile/android`:

```bash
MIRU_BUILD_PYTHON=/mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk timeout 360 ./gradlew --offline --no-daemon --max-workers=2 -PsoraLive2d=false -PsoraWakeRuntimeDir=/mnt/data/Companion/recovery/backend_52/artifacts -PsoraWakeModelDir=/home/imam/Projects/openwakeword-train/model/en/vosk-model-small-en-us-0.15 :app:assembleDebug :app:assembleDebugAndroidTest :app:testDebugUnitTest
```

Exit 0; 26 JVM tests, zero failures/errors/skips. Freeze APKs before changing build identity. Synthetic generated PCM only, no ambient/user recordings. From repository root:

```bash
PYTHONPATH=. .venv/bin/python -m scripts.qualify_foreground_wake --apk /mnt/data/Companion/recovery/backend_53/artifacts/runtime-app.apk --test-apk /mnt/data/Companion/recovery/backend_53/artifacts/runtime-test.apk --payload /mnt/data/Companion/recovery/backend_53/cases.tar --aapt /home/imam/Android/Sdk/build-tools/36.0.0/aapt --raw-logs /mnt/data/Companion/recovery/backend_53/device --output docs/verification/backend_53/motorola_runtime.json
```

Exit 0; actual production decoder 13 synthetic cases passed, command endpoint/silence and denied microphone refusal passed, disposable APKs removed, daily APK unchanged. No real microphone recording or live hands-free acceptance.

Daily candidate build adds the existing `--init-script /mnt/data/Companion/recovery/backend_46/phoneprobe.init.gradle` and `-PsoraDebugVoiceLibs=/mnt/data/Companion/recovery/backend_46/approved-jni`, retaining both runtime/model inputs; task `:app:assembleDebug`. Candidate byte/signature and private-backup update checks must pass before installation.

```bash
python3 scripts/check_history_append_only.py f516ac20a0962ba3a9c450f790b071de7baf69ee
git diff --check
bash scripts/scan_secrets.sh
```

Run final preservation/secret/staged checks before origin-only publication. No final visual design, background microphone, battery qualification or changed approved synthesis is claimed.

Guarded promotion (owner confirmed phone availability; process in progress):

```bash
PYTHONPATH=. .venv/bin/python -m scripts.promote_phone_debug_update --candidate /mnt/data/Companion/recovery/backend_53/artifacts/daily-wake-candidate.apk --previous /mnt/data/Companion/recovery/backend_50/artifacts/daily-requests-candidate.apk --private-backup-parent /home/imam/.codex/visualizations/2026/11/06/01a1b234-e07c-7f00-977d-4d2b2c933bfb/sora-private-backups --aapt /home/imam/Android/Sdk/build-tools/36.0.0/aapt --apksigner /home/imam/Android/Sdk/build-tools/36.0.0/apksigner --allow-wake-additions docs/verification/backend_53/reviewed_wake_additions.json --output docs/verification/backend_53/promotion.json --apply
```

Candidate SHA-256: `9ff79290e55c5cb580526d8ce81953d644e041c308d177c72e02de8027fe77ae`. Once installed, repeating this command against the old previous APK intentionally refuses. No microphone activation by assistant; owner Enable and real wake/reply acceptance remain separate.

Promotion outcome: initial backup checksum refusal before installation, followed by one fresh retry with unchanged guards; exit 0 with verified backup/data/account/voice preservation. See promotion/refusal receipts. Read-only post-update defaults check confirmed reminder opt-in/service and unextracted wake assets. Owner live acceptance is pending.
