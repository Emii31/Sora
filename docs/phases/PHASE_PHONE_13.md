# Phone-first phase 13 — Per-turn Android voice timing

Starting checkpoint `8ad178b`.

The debug voice app samples Android's battery plug status at button release and submits it with that turn. The native bridge appends one JSON line per played reply to the app-private `files/debug-voice/voice-turns.jsonl`. Each record includes the release timestamp, recognition time, chat time, speech synthesis startup, and time from the first PCM chunk to estimated speaker onset. Power state is nullable. A value of 0 means Android reports battery power at release and 2 identifies USB power. These describe the power source at the instant of release.

The timing records contain no raw audio or transcripts. The fixture check records whether the recognizer matched the test phrase. The device comparison repeats the same spoken phrase and retains the generated replies only in the app's normal local chat history.

The update also fixes reopening an installed voice profile. The backend stores the plain HTTP loopback address without its scheme. The startup check now accepts that saved address for the bundled chat model.

## Verification

- Built the native bridge using `bash build-driver.sh` in `/mnt/data/Companion/recovery/phase_phone_13`, exit 0.
- Built the debug APK with Gradle `--offline --no-daemon --max-workers=2 -PsoraDebugVoiceLibs=/mnt/data/Companion/recovery/phase_phone_13/jni :app:assembleDebug`, exit 0. APK SHA-256 `d6e45f3124a740f4e7e2701b803760e7aaec3f143da2ddd352e21ed966021b6c`. ZIP verification and `adb -d install -r` succeeded. The installed local profile reopened and the voice runtime reached ready.
- With disposable `DATA_DIR` values, ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_android_embedded_shell.py tests/test_chat_completed_turn.py tests/test_voice_context.py` and `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_owner_ai_config.py`. All 40 focused tests passed.
- Read `files/debug-voice/voice-turns.jsonl` after USB reconnect and ran the local collector, exit 0. It verified two distinct release timestamps and that the timing stages add up to each recorded duration. The owner confirmed hearing both replies. Both matched the test phrase and had zero underruns. [Device evidence](../verification/phase_phone_13/motorola-voice-timings.json).

| Measured stage | USB power | Battery |
| --- | ---: | ---: |
| Release to estimated speaker onset | 3.98 s | 4.80 s |
| Chat | 1.07 s | 1.90 s |
| Speech request to first PCM | 1.70 s | 1.64 s |
| First PCM to estimated speaker onset | 0.82 s | 0.77 s |

Chat varied most between these two turns. Each power state has one observation, and conversation history advanced between turns. The readings do not establish an effect of power state. The next latency experiment can keep the same voice and measure a shorter playback buffer on repeated matched replies, with underruns as the quality check.
