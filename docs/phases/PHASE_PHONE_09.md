# Phone-first phase 9 — Warm the first local voice reply

Starting checkpoint: `9a33d95`.

The new `POST /api/client/voice/warmup` route requires the Android native secret, an authenticated account, loopback and an embedded local-only app. It uses the same fast voice prompt and current account context as a completed voice reply. It gives the local provider one output token to populate its prompt cache, discards the output and leaves chat history untouched. It skips warmup while chat or another warmup is active and does not retry provider failures. The regular Android UI has no caller yet.

The disposable Android benchmark compares first and second responses after cache reset, with the app warmup route called only for the warm condition. Sessions run cold, warm, warm, cold. Each starts with a fresh disposable account and the Qwen model already loaded. The same two prerecorded utterances run through one local Whisper Tiny decoder, the actual embedded voice chat route and the approved Sopro voice. The measurement starts at a synthetic release marker before recognition. It excludes the warmup itself, which is reported separately. USB stages and collects the test. The microphone stays closed.

## Motorola results

| Metric | Cold prompt cache | Prewarmed prompt cache |
| --- | ---: | ---: |
| First reply to speaker, median | 8.622 s | 4.631 s |
| First reply chat stage, median | 5.359 s | 1.308 s |
| First reply prompt evaluated, median | 259 tokens | 11 tokens |
| Second reply to speaker, median | 5.064 s | 4.562 s |

The warmup request took a median of 3.747 seconds before the first measured press. This moves prompt work earlier. A first press while warmup is still running may see less benefit. The exact generated replies varied between runs, so the measured first-reply improvement includes generation variation. Native model logs confirm prefix reuse independently. All four sessions recalled blue on the second turn, with eight exact saved-to-spoken replies and zero underruns. The warm first reply remained above the two-second target.

## Verification and handoff

- Built the full Python 3.12 test APK with Gradle `--offline --no-daemon --max-workers=2 :app:assembleDebug`, exit 0. SHA-256 `6e61592b5b5b944e0d077b436032aa4b37d0bb817197e7f387472116297c1560`.
- From `/mnt/data/Companion/recovery/phase_phone_09`, ran `bash build-driver.sh`, `bash with-awake-phone.sh python3 -B stage.py`, `bash with-awake-phone.sh python3 -B run_device.py` and `python3 -B summarize.py`, final exit 0 for each. An initial run stopped before measurement when the optional slot-erasure API returned 501. The final harness starts a fresh llama.cpp process for each trial to establish an empty prompt cache. The harness verified account isolation, saved-text parity, empty USB forwarding and temporary runtime cleanup. [Device evidence](../verification/phase_phone_09/motorola-voice-warmup.json).
- From the repository, ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_chat_completed_turn.py tests/test_fast_local_chat.py tests/test_chat_preflight_routing.py tests/test_voice_context.py tests/test_android_embedded_shell.py` with a disposable `DATA_DIR`, exit 0. 50 passed and one optional live test skipped.
- Changed `app.py`, `core.py`, `prompt.py`, targeted tests and project records. The recovery directory contains the pre-edit files and scratch benchmark.

Next phase: connect the warmup to actual voice screen entry and move the push-to-talk workflow toward an app-managed phone runtime. Verify the first live turn and immediate presses during warmup. Preserve the approved Sopro voice.
