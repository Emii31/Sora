# Phase 51 — Phone-only hands-free readiness

2026-12-04. Status: verified assessment (not a hands-free feature or recognition-quality acceptance). Baseline: 0fe640558186151b11a937e9d45cb0da0fbc37cf. Phase 50 owner call-preparation/review/cancel accepted. Daily voice, ASR/native binaries, contact data and reminders remain unchanged.

Assess the Motorola's platform on-device recognition support without recording, requesting microphone permission, downloading language packs, starting continuous recognition or altering the daily app. Use a disposable marker/package-guarded test with debug-only recognition-service package visibility. Query availability and, where supported, installed/offline English support through the on-device factory and support-check API; never use the generic cloud-capable recognizer or startListening. Remove test apps and preserve the installed daily APK.

This probes a potential short-utterance component after a wake, not a wake detector or proof of battery/performance/accuracy. Android documents SpeechRecognizer as unsuitable for continuous recognition. An actual low-power wake design must remain separate and owner-enabled. Existing laptop Vosk wake grammar already uses explicit phonetic Sora matches because the small English vocabulary lacks Sora; audit that implementation before inventing a new workaround. Do not substitute generic cloud recognition or a different speaking voice.

References: [SpeechRecognizer APIs and limitations](https://developer.android.com/reference/android/speech/SpeechRecognizer), [RecognitionSupport](https://developer.android.com/reference/android/speech/RecognitionSupport), [Vosk Android](https://alphacephei.com/vosk/android), [Vosk model resources](https://alphacephei.com/vosk/models). Existing source: voice_input.py. No final app design, peer, phone communication or default-assistant change.

## Motorola findings

Actual disposable test passed on reported API 37. Generic recognition service and explicit on-device service are available. On-device support query completed without microphone permission; English appears in installed, pending and supported offline-language lists. These are aggregate English flags, not a claim that a specific locale is fully installed, or that actual utterance recognition works. No startListening, recording, generic recognizer construction or model download was requested. Daily APK preserved and not force-stopped; test apps removed. Canonical evidence: `docs/verification/backend_51/motorola_capability.json`.

Audited the existing Vosk wake implementation and Phase 4.5 record. A compatible small English Vosk model already exists at `/home/imam/Projects/openwakeword-train/model/en/vosk-model-small-en-us-0.15`; the project environment already has Vosk. No custom ONNX/TFLite wake model was found in that workspace's model/training_runs directories. Do not access its ambient/user recordings. Existing restricted wake grammar and prior synthetic negatives can be reused for phone-only qualification rather than repeat voice/model auditions or train a new model blindly.

Decision: platform on-device recognition may be investigated for bounded utterances, but is not selected as an all-day wake loop. Keep the accepted Small recognizer/Sopro speaking pipeline unchanged. Next Phase 52 qualifies a lightweight local wake component using existing model/grammar and synthetic audio in a disposable phone app; no real microphone or daily-app changes until its behavior/resource use is established. Battery/false-trigger rates, real voice wake, screen-off microphone lifecycle and actual continuous hands-free operation remain unverified.

Commands (repository root unless Android build):

```bash
# /mnt/data/Companion/Miru/miru-mobile/android
MIRU_BUILD_PYTHON=/mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk timeout 360 ./gradlew --offline --no-daemon --max-workers=2 -PsoraLive2d=false :app:assembleDebug :app:assembleDebugAndroidTest
# /mnt/data/Companion/Miru
PYTHONPATH=. .venv/bin/python -m scripts.qualify_speech_capability --apk /mnt/data/Companion/recovery/backend_51/artifacts/capability-app.apk --test-apk /mnt/data/Companion/recovery/backend_51/artifacts/capability-test.apk --aapt /home/imam/Android/Sdk/build-tools/36.0.0/aapt --raw-logs /mnt/data/Companion/recovery/backend_51/device --output docs/verification/backend_51/motorola_capability.json
```

Both exited 0; one actual Android instrumentation test passed. No production code/audio change requires a daily update here. Before publication run history-prefix and staged whitespace checks against baseline 0fe6405. Raw synthetic tooling logs/APKs remain outside Git.
