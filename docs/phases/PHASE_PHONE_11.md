# Phone-first phase 11 — App-owned Android voice runtime

Starting checkpoint: `1911a27`.

The Android debug voice activity starts its embedded backend and owns the chat, Sopro and voice bridge processes. The bridge owns Whisper and opens the AAudio player for replies. The activity generates a new disposable bridge nonce on each entry. The account credential goes through the bridge's private process input. Leaving the screen stops the workers. Native parent-death handling also covers the app process being stopped.

The opt-in debug Gradle property `soraDebugVoiceLibs` takes an external native bundle. Android extracts its executables from the APK, while the model weights and reference audio remain data in private app storage. The debug build retains the approved Sopro voice. The repository ships no model weights or native binaries in this checkpoint. [Android executable storage requirements](https://developer.android.com/about/versions/10/behavior-changes-10#execute-permission), [Android Gradle packaging reference](https://developer.android.com/reference/tools/gradle-api/8.9/com/android/build/api/dsl/JniLibsPackaging)

## Motorola results

The app launched the three top-level workers as direct children. Whisper was a child of the bridge and ran under the same Android app UID. A first launch became ready in 8.201 seconds. Closing the voice screen removed all voice workers, loopback listeners and the private session marker. Reopening took 6.190 seconds, created a new session nonce and retained the saved exchange. Force-stop also removed all the workers and listeners.

After chat warmup, one synthetic clip was recognized exactly and played through the Motorola speaker in 8.405 seconds with zero underruns. This was the first Sopro request after startup, with no synthesis warmup. First PCM from Sopro took 5.743 seconds. This measurement includes no microphone capture and does not meet the two-second goal.

USB was used to install the APK, copy the disposable model data, start the visible activity and collect evidence. The app started every inference worker. The harness used no port forwarding and the USB cable remained connected. The app and model copies were removed after verification.

## Verification and handoff

- From `/mnt/data/Companion/recovery/phase_phone_11`, ran `bash build-driver.sh`, `bash with-awake-phone.sh python3 -B stage.py` and `bash with-awake-phone.sh python3 -B run_device.py`. All exited 0. The recovery directory contains staging scripts and native bundle hashes.
- Built the full Python 3.12 debug APK in the Android worktree with Gradle `--offline --no-daemon --max-workers=2 -PsoraDebugVoiceLibs=/mnt/data/Companion/recovery/phase_phone_11/jni :app:assembleDebug`, exit 0. SHA-256 `bcbe9a59c30ef80286c466ecc9eb6430859d47bdf6b0722d94abcf6428263cd7`. APK inspection found all six optional ARM64 worker entries.
- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_android_embedded_shell.py tests/test_chat_completed_turn.py tests/test_fast_local_chat.py tests/test_voice_context.py` with a disposable `DATA_DIR`, exit 0. 40 passed and one skipped.
- Changed the debug voice screen, its runtime supervisor, the optional debug bundle packaging, two native bridge sources, project records and [sanitized device evidence](../verification/phase_phone_11/motorola-app-owned-voice.json).

Next phase: give the app a local model setup flow and verify that it can enter voice mode on the Motorola with USB disconnected. Test a silent Sopro warmup early enough to reduce first-use delay without changing the approved voice.
