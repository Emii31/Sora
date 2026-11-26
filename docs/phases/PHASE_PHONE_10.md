# Phone-first phase 10 — Warmup on Android voice-screen entry

Starting checkpoint: `ed7d08f`.

The native push-to-talk prototype now lives in the repository's Android debug source set. On first foreground entry it checks the disposable loopback session nonce and the active local profile, then calls the Phase 9 warmup endpoint using Android's existing private credentials. Warmup has its own worker. The button can start the recorder independently. The screen shows “Recording” and gives a haptic cue only after Android starts capture.

The debug manifest adds the test activity and microphone permission. Release builds do not include this source set. This checkpoint uses the same approved Sopro voice and existing disposable external model runner on the phone. Runtime packaging and production voice-screen navigation are still open.

## Motorola results

- Screen entry started warmup automatically. It took 4.378 seconds to return HTTP 200.
- A short automated press opened the Android recorder 65 ms after the press, 3.410 seconds before warmup completed. It released 3.356 seconds before completion and left history empty. This case verifies opening and releasing the microphone during warmup. A full spoken clip submitted during warmup remains unmeasured.
- After warmup, the owner spoke the prompted phrase. Whisper Tiny recognized it exactly. The approved Sopro reply began 4.779 seconds after release, had zero underruns, and matched the saved app reply. The owner confirmed hearing it. The live turn is one observation and still exceeds the two-second goal.

## Verification and handoff

- Built the full Python 3.12 test APK in the existing Android worktree with Gradle `--offline --no-daemon --max-workers=2 :app:assembleDebug`, exit 0. SHA-256 `b66b58970363ec8eeb26cce86e37337565fe30d68241fefaa6c40f27968e8cb2`.
- From `/mnt/data/Companion/recovery/phase_phone_10`, ran `bash build-driver.sh`, `bash with-awake-phone.sh python3 -B stage.py` and `bash with-awake-phone.sh python3 -B run_device.py`, final exit 0 for each. Early automation attempts failed on the UI-dump destination, Android's all-caps button label and input during the activity transition. The final harness used an app-scoped UI dump, case-insensitive selection, and a short wait after launching the activity. The launcher verified the silent input did not write history, a wrong nonce was rejected, the live turn produced two messages, and the temporary APK and listeners were removed. USB forwarding remained empty. The [device evidence](../verification/phase_phone_10/motorola-voice-screen.json) contains no microphone audio or transcript.
- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_chat_completed_turn.py tests/test_fast_local_chat.py tests/test_android_embedded_shell.py tests/test_voice_input.py tests/test_voice_context.py` in a disposable `DATA_DIR`, exit 0. 80 passed and seven skipped.
- Tracked changes cover the Android debug activity and manifest, project records, and sanitized evidence. Scratch benchmark files and pre-edit copies are in the recovery directory.

Next phase: move the phone model runtime under app lifecycle control and verify it can start and stop without a USB-launched worker. Keep push-to-talk and the approved Sopro voice.
