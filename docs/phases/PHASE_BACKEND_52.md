# Phase 52 — Synthetic offline wake component on the Motorola

2026-12-04. Status: verified synthetic component qualification, not live/background wake acceptance. Baseline: 32a9d7c9730f079ccad0ad8b55ad568bfdca84f5. Phase 51 platform capability metadata verified; this phase tests a separate local wake component, not a replacement speaking/utterance voice.

Reuse the existing small English Vosk model and explicit phonetic Sora grammar. Add opt-in Android-test-only Vosk/JNA dependencies pinned to official-demo versions/hashes and a separate wakeProbe source set. No dependency/native/model addition to production APKs. Generate synthetic PCM only; transfer verified model/fixtures into a fresh disposable test account/package, never the daily app. Measure detection/rejection and decode timing/PSS, including a continuous synthetic stream. No AudioRecord, microphone grant, background service, cloud inference, real recordings or owner APK change.

This is component qualification, not all-day wake/battery/false-trigger acceptance. Continuous real microphone capture, lifecycle/stop/account controls, speaker feedback and wake→approved voice integration require a later explicit owner-enabled implementation after this evidence. Keep approved Small ASR/Sopro and accepted reminder/phone task behavior unchanged. Do not access existing ambient/user recordings or train a new model blindly.

Dependency versions follow [official Vosk Android demo](https://github.com/alphacep/vosk-android-demo/blob/master/app/build.gradle): Vosk 0.3.75 and JNA 5.18.1 AARs. Source API: [Recognizer](https://github.com/alphacep/vosk-api/blob/master/java/lib/src/main/java/org/vosk/Recognizer.java). Existing wake policy: voice_input.py and Phase 4.5; model source/license: [Vosk models](https://alphacephei.com/vosk/models). Local dependency/model hashes, commands and results will be recorded; binaries/weights/synthetic audio remain outside Git.

## Work checkpoint

Pinned AARs downloaded from Maven Central into `/mnt/data/Companion/recovery/backend_52/artifacts/`; SHA-256 enforced by the opt-in `soraWakeProbeDir` Gradle property. The wakeProbe source set and dependencies apply only to androidTest, not the daily APK. Generated 13 local synthetic PCM cases (US/GB wake, confusers, longer/quoted phrases, noise, silence, mixed stream), plus a hashed existing-model inventory and external payload tar. No real/ambient recordings accessed. Existing host wake tests passed: 9 passed, 37 deselected (`existing_wake_tests.txt`).

First test build found Java API/type mistakes (`Files.readString`, PSS long types); corrected to readAllBytes/long and rebuilding. No phone wake result or daily change is claimed yet. Pending: freeze APKs, verify test-only native packaging, run `scripts/qualify_offline_wake.py` with external payload, inspect actual detection/RTF/PSS and clean test packages. Artifacts/raw logs stay outside Git; final component result must be clearly separated from actual microphone/battery/live wake acceptance.

## Verified outcome

Corrected build exited 0. Actual Motorola test passed all 13 generated cases: US/GB synthetic wakes, confusers, quoted/longer phrases, other-assistant phrase, silence/noise and mixed stream (two expected wakes). 56.072 seconds of synthetic PCM decoded in 1.902 seconds; wall RTF 0.03392. Model load 733 ms. PSS before 56,749 KiB; loaded 184,322 KiB; delta 127,573 KiB (~124.6 MiB). These are bounded probe observations, not battery, real-time microphone scheduling or real-speaker accuracy guarantees. No microphone grant/capture, speaking/utterance model access or daily-app change; test APKs removed. No custom-model training or additional voice audition.

Gradle packaging verified Vosk/JNA native libraries in the test APK only and absent from the target/production APK. AAR hashes are enforced before build; transferred model/PCM hashes and exact parity with voice_input.py grammar/matches were verified in the actual test. Public dependency/model inventories contain only public-weight hashes and generated-case metadata. No raw real audio or private data enters Git.

Evidence: `docs/verification/backend_52/{existing_wake_tests.txt,packaging.json,motorola_wake_component.json,dependency_inventory.json,model_inventory.json}`. Raw tooling logs, weights, generated PCM and APKs remain under external `/mnt/data/Companion/recovery/backend_52/`.

Commands:

```bash
# /mnt/data/Companion/Miru
SORA_TEST_VOICE_MODEL_DIR=/home/imam/Projects/openwakeword-train/model/en/vosk-model-small-en-us-0.15 PYTHONPATH=. .venv/bin/python -m pytest tests/test_voice_input.py -k 'wake' -q
# /mnt/data/Companion/Miru/miru-mobile/android
MIRU_BUILD_PYTHON=/mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk timeout 360 ./gradlew --offline --no-daemon --max-workers=2 -PsoraLive2d=false -PsoraWakeProbeDir=/mnt/data/Companion/recovery/backend_52/artifacts :app:assembleDebug :app:assembleDebugAndroidTest
# /mnt/data/Companion/Miru
PYTHONPATH=. .venv/bin/python -m scripts.qualify_offline_wake --apk /mnt/data/Companion/recovery/backend_52/artifacts/wake-app.apk --test-apk /mnt/data/Companion/recovery/backend_52/artifacts/wake-test.apk --payload /mnt/data/Companion/recovery/backend_52/wake-payload.tar --aapt /home/imam/Android/Sdk/build-tools/36.0.0/aapt --raw-logs /mnt/data/Companion/recovery/backend_52/device --output docs/verification/backend_52/motorola_wake_component.json
```

All exited 0 after the test-only compilation repair; 9 existing wake tests passed (37 deselected) and one Android instrumentation test passed. Next Phase 53 can integrate an explicitly enabled foreground-only wake→command→approved reply prototype, pausing on reply, leaving the screen, account change or permission loss. It must keep all existing voice/model bytes intact and qualify new supplemental wake dependencies explicitly before any daily update. No always-on/background guarantee or automatic microphone activation follows from this component result.
