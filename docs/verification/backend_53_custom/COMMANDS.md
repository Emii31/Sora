# Phase 53B commands and acceptance

Repository root `/mnt/data/Companion/Miru`. Supplied head and installed public feature models inspected as ONNX data only, no user recordings/training scripts executed. Head shape [1,16,96] -> [1,1], standard ONNX IR9/opset13. Sidecar saved threshold .3; owner reported earlier own-voice success.

```bash
/home/imam/Projects/openwakeword-train/.venv/bin/python -I /mnt/data/Companion/Miru/scripts/benchmark_custom_wake.py --model /home/imam/Projects/openwakeword-train/openwakeword/hey_sora.onnx --feature-models /home/imam/Projects/openwakeword-train/.venv/lib/python3.14/site-packages/openwakeword/resources/models --fixtures /mnt/data/Companion/recovery/backend_52/payload --output /mnt/data/Companion/Miru/docs/verification/backend_53_repair/supplied_model_smoke.json --probe-payload /mnt/data/Companion/recovery/backend_53_custom/payload
```

Exit 0. Export directory is fresh-only; model/PCM/golden binaries remain outside Git. Corpus pinned to the original generated manifest, no private recording input.

From Android directory:

```bash
MIRU_BUILD_PYTHON=/mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk timeout 360 ./gradlew --offline --no-daemon --max-workers=2 -PsoraLive2d=false -PsoraOnnxWakeProbeDir=/mnt/data/Companion/recovery/backend_53_custom/artifacts :app:assembleDebug :app:assembleDebugAndroidTest
```

Exit 0. Initial dependency-loading instrumentation failure cleaned up; explicit ONNX dependency load fixed it. Shared pipeline test rebuilt with assembleDebugAndroidTest. Frozen shared APK then:

```bash
PYTHONPATH=. .venv/bin/python -m scripts.qualify_onnx_wake --apk /mnt/data/Companion/recovery/backend_53_custom/artifacts/onnx-app.apk --test-apk /mnt/data/Companion/recovery/backend_53_custom/artifacts/onnx-test-shared.apk --payload /mnt/data/Companion/recovery/backend_53_custom/payload.tar --aapt /home/imam/Android/Sdk/build-tools/36.0.0/aapt --raw-logs /mnt/data/Companion/recovery/backend_53_custom/device-shared --output docs/verification/backend_53_custom/motorola_shared_pipeline.json
```

Exit 0: 13 score streams matched host, maximum error .00000650, RTF .06458. No microphone or daily update; test APKs removed.

Live checker built using `-PsoraOnnxWakeLiveDir=/mnt/data/Companion/recovery/backend_53_custom/artifacts` instead of probe property; task assembleDebug. Live assets contain only three model files, generated zero-input warm features and manifest with saved threshold .3. Internet/exact-alarm permissions removed, MainActivity disabled, only owner Start/Stop capture, 90-second deadline. Install/collect:

```bash
PYTHONPATH=. .venv/bin/python -m scripts.prepare_onnx_wake_check --apk /mnt/data/Companion/recovery/backend_53_custom/artifacts/wake-live-check.apk --aapt /home/imam/Android/Sdk/build-tools/36.0.0/aapt --apksigner /home/imam/Android/Sdk/build-tools/36.0.0/apksigner --control /mnt/data/Companion/recovery/backend_53_custom/live-control.json --output docs/verification/backend_53_custom/live_preparation.json
PYTHONPATH=. .venv/bin/python -m scripts.finish_onnx_wake_check --control /mnt/data/Companion/recovery/backend_53_custom/live-control.json --output docs/verification/backend_53_custom/owner_live_check.json --remove
```

Both exit 0. Owner explicitly opened/started/stopped test, accepted wakes and confirmed extra utterances explaining six counts. No audio saved/sent, temporary app removed, daily APK unchanged. Live-control receipt outside Git contains device ownership hash and must not be published. Earlier Vosk repair deployment incomplete; do not assume its candidate installed. Next custom conversation integration with strict update/data preservation.

```bash
python3 scripts/check_history_append_only.py b4b79b1305f590948c4526b2d1264170d7f188da
git diff --check
bash scripts/scan_secrets.sh
```

Checks passed; final staged review required before origin-only publication.
