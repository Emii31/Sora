# Phase 55 evidence

Baseline `afb3d3d06833f47e3164decbdf18ebf2079d7a42`, 2026-12-04.

- `jvm_results.json`: 35 tests, zero failures/errors/skips. Standard build exited 0.
- `updater_tests.txt`: `PYTHONPATH=. .venv/bin/python -m pytest tests/test_phone_update_preflight.py -q`, exit 0, 20 passed.
- `device_guard_results.txt`: actual Motorola fresh disposable standard/test packages, exact BackgroundVoiceGuardInstrumentedTest class and guard marker; 3 passed. No microphone permission, native voice startup or personal data. Both packages removed.
- `source_hashes.json`, `standard_artifacts.json`: qualified source and frozen test APK identity.

Build command with the existing local Python 3.12/JDK 21/Android SDK environment:

```sh
./gradlew --offline --no-daemon --max-workers=2 -PsoraLive2d=false -PsoraBackgroundVoice=true -PsoraWakeRuntimeDir=/mnt/data/Companion/recovery/backend_52/artifacts -PsoraWakeModelDir=/home/imam/Projects/openwakeword-train/model/en/vosk-model-small-en-us-0.15 -PsoraOnnxWakeRuntimeDir=/mnt/data/Companion/recovery/backend_53_custom/artifacts :app:assembleDebug :app:assembleDebugAndroidTest :app:testDebugUnitTest
```

Daily variant uses the existing phoneprobe init script and approved-jni input. Full logs/APKs remain outside Git at `/mnt/data/Companion/recovery/backend_55/`. All 32 current natives and existing model/wake assets must remain byte-identical; no preservation exception is authorized by this phase.

Battery samples use Android's charge counter in microampere-hours and power-source broadcast. Unsupported/invalid readings remain null; charging/unknown power prevents drain calculations. Samples describe the whole phone, not isolated Sora energy. No short-run all-day extrapolation. Reference: https://developer.android.com/reference/android/os/BatteryManager.

Private cache holds only the last controlled-stop report: requested/elapsed duration, fixed stop-reason enum, wake/HTTP reply/no-speech counters and battery samples (15 fields). No token, profile, text or audio. On abrupt OS death there may be no new report. Capture the prior report/hash before each qualification run and require fresh evidence afterward; check the Android service state independently. Metadata never enables or resumes listening.

Daily candidate review, guarded installation and real unplugged extended-mode acceptance remain pending. A brief successful 60-minute-mode run will establish selection/start/turn/Stop/report behavior, not completion of a full hour or all-day endurance.

`candidate_review.json`: final daily build/preflight exit 0; all 32 natives, 20 old/custom wake assets and voice-model manifest preserved without exceptions. `backup_space_precheck.json` is an approximate live size check; the existing updater still enforces its exact quiescent disk guard. Source scanner exited 0.

`promotion.json`: guarded update succeeded with all native/model bytes and private account data preserved. `post_update_defaults.json`: independently verified installed hash, reminder/profile preservation, inactive background mode before owner activation and absent prior report. Real unplugged extended-mode acceptance/report pending. Source checkpoint 90dce6b verified on origin/main.
