# Phone-first phase 5 — Measure the embedded app voice path

Starting checkpoint: `168ab15`.

This benchmark connects the previously approved Sopro delivery to the embedded Android chat API through a temporary native driver. It reuses the Phase 4 debug APK and its authenticated `turn_complete` path. It exercises the app's actual reply and account history instead of a standalone chat worker. There are no production app, voice preset or model changes in this phase.

The Motorola replays five prerecorded synthetic utterances at 20 ms intervals. The energy endpoint waits for 1.2 seconds of quiet. Resident Whisper tiny.en recognizes the clip, the embedded app generates via phone-local Qwen2.5 1.5B Instruct, and the driver waits for the corresponding saved assistant message. Sopro speaks that exact text using the approved reference, the existing two-thread profile and seed 9000. The AAudio player uses a 0.75-second initial buffer and confirms audio drain through the built-in speaker. The reported onset uses the AAudio monotonic frame timestamp and the first speech-level PCM window.

USB stages and launches the test and collects logs. Model requests, the test utterance audio and playback PCM stay on the Motorola during each measured turn. The test uses disposable app storage and keeps the microphone closed.

## Results

| Replay | Speech end to speaker | Audio duration | Android underruns |
| --- | ---: | ---: | ---: |
| Favorite color | 11.03 s | 8.82 s | 0 |
| Tea | 5.62 s | 4.01 s | 0 |
| Recall | 8.42 s | 17.18 s | 9 |
| Long day | 8.02 s | 3.91 s | 0 |
| Cookie | 7.52 s | 3.57 s | 0 |
| Median | 8.02 s | 4.01 s | 0 |

All five recognized utterances received an assistant reply and the phone drained each audio stream. The spoken text matched all five saved app replies, and the app recalled blue after the intervening tea turn. The long-day fixture lost the intended wording; Whisper returned “I have a long day.” The recall reply had nine output underruns. This path missed the two-second live conversation target on every measured turn.

Median stage timings were 1.20 s for the quiet endpoint, 0.33 s for recognition, 3.45 s from app dispatch to saved reply, and 1.93 s from starting Sopro to first PCM. First PCM precedes audible output. The first reply also paid the app's initial prompt processing cost. The model was resident, and the app's prompt cache had yet to be primed. Phase 4.66 used a different prompt and chat runtime, so those results do not isolate the effect of the API connection.

## Verification and handoff

- From `/mnt/data/Companion/recovery/phase_phone_05`, ran `bash build-driver.sh`, `bash with-awake-phone.sh python3 -B stage.py` and `bash with-awake-phone.sh python3 -B run_device.py`. All exited 0. The launcher verified input hashes during staging, the reactive_fast policy, exact saved text, and removal of the temporary APK and model copies. ADB forward and reverse lists stayed empty. The scratch sources and logs remain in that recovery directory.
- From the repository, ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_chat_completed_turn.py tests/test_voice_input.py tests/test_voice_sopro_live.py tests/test_voice_playback_diagnostics.py tests/test_voice_brain.py tests/test_voice_context.py` with a disposable `DATA_DIR`. Exit 0, 94 passed and six skipped.
- [Synthetic device measurements](../verification/phase_phone_05/motorola-app-voice.json) and project records are the tracked changes. The latest core code is in the reusable Phase 4 APK. Live microphone, voice controls in the app and production model management remain open.

Next phase: add a dedicated short spoken-reply policy for completed voice turns, preserving the approved voice and chat history. Use the five fixtures to check recall, onset and underruns against this baseline before adding live microphone controls.
