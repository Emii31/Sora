# Phone-first phase 7 — Push-to-talk prototype

Starting checkpoint: `0a4ed64`.

The disposable Android test app shows a native **Hold to talk** button. Android asks for microphone access before recording. The test captures bounded mono PCM while the button is held and releases the microphone before submitting it. Cancelling the press or losing foreground access during capture discards the clip. Input below the speech threshold leaves chat history untouched.

The authenticated test listener accepts the clip over phone loopback with a per-session nonce. Whisper transcribes it, then the embedded app receives a completed voice reply request. The listener awaits the matching saved assistant text and sends it to the approved Sopro voice. AAudio measures first speech at the Motorola speaker and confirms output drain. Releasing the button removes the earlier 1.2-second silence gate. The test app includes the microphone permission and activity in the disposable build only.

Timing starts at the Android button-release timestamp or the synthetic fixture marker. It uses the same monotonic clock on the phone for capture handoff, recognition, chat, and estimated speaker onset. The report contains numeric timings and expected-phrase checks. The temporary PCM file is removed after recognition. USB stages the binaries and collects measurements, with no ADB forward or reverse mappings.

## Results

| Input | Release to ASR start | Release to speaker | Underruns |
| --- | ---: | ---: | ---: |
| Prerecorded synthetic fixture | 0.080 s | 8.213 s | 0 |
| Owner speaking into Motorola | 0.096 s | 4.540 s | 0 |

The owner's turn used the physical Android recorder and the owner confirmed hearing Sora's reply through the phone. Local recognition took 0.310 s. The live transcript got “blue” and missed “favorite color.” The synthetic fixture passed the exact-phrase check. The two timings come from different turns with different history and prompt-cache state. They demonstrate that release dispatches promptly and give no matched latency estimate. The live turn missed the two-second target.

The app saved two messages per completed turn. A silent fixture returned HTTP 422 without writing to chat history, and a fixture without the correct nonce returned HTTP 403. The test package, model copies and temporary listeners were removed after the test. The production app still has no push-to-talk control.

## Verification and handoff

- Ran `bash build-driver.sh` in `/mnt/data/Companion/recovery/phase_phone_07`, exit 0. This directory keeps the temporary Java activity, native HTTP bridge and scripts for the next session.
- Ran Gradle `--offline --no-daemon --max-workers=2 :app:assembleDebug` in the Python 3.12 worktree, exit 0. Scratch APK SHA-256 `3a5300f77cb5235d47429dfd1047a27fa28d707f98a53d57fa648e30bdb54285`. Restored the scratch build manifest and removed its test activity source from the build worktree.
- Ran `bash with-awake-phone.sh python3 -B stage.py`, exit 0. Ran `bash with-awake-phone.sh python3 -B run_device.py`; stopped it after hearing confirmation because the driver was still waiting for a perfect transcription, exit 130. Independently verified the test APK and scratch directory were absent, the four loopback services were stopped, the USB forwarding lists were empty and stay-awake was restored to 0.
- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_chat_completed_turn.py tests/test_voice_input.py tests/test_voice_context.py tests/test_voice_playback_diagnostics.py tests/test_android_embedded_shell.py` with a disposable `DATA_DIR`. Exit 0, 79 tests passed and six skipped.
- Tracked changes cover project records and [sanitized device measurements](../verification/phase_phone_07/motorola-push-to-talk.json). No microphone audio or live transcript was retained after device cleanup.

Next phase: qualify recognition of short live utterances with the phone microphone before promoting the push-to-talk control. Use a small phrase set, keep the approved Sopro voice, and track transcript accuracy alongside response onset.
