# Phone-first phase 6 — Short spoken replies through the embedded app

Starting checkpoint: `7a3ab3a`.

The authenticated, local-only Android chat route now accepts `voice_reply: true` with an explicit completed JSON turn. Fast local chat uses the existing voice prompt for that reply, including one short sentence for normal conversation, recent history and account memory. The request keeps the same acknowledgement and saved reply. The flag is internal to the worker and a normal completed text turn continues using the text prompt. A voice batch is rejected by the worker if current policy would otherwise send it through the full agent. The approved Sopro model, reference and synthesis settings stay in use.

The Android comparison replays the five Phase 5 recordings with the option off and on. Both passes use the same APK, model, token limit, endpoint, playback buffer and phone speaker. Each pass starts with a new disposable app account and a warmed inference server. Whole-session order is fixed, with the text prompt first, so thermal and cache effects are possible. The driver waits for the app's matching saved reply before sending that text to Sopro. The microphone stays closed.

## Results

| Replay | Text prompt to speaker | Spoken prompt to speaker |
| --- | ---: | ---: |
| Favorite color | 10.777 s | 11.682 s |
| Tea | 5.706 s | 5.674 s |
| Recall | 5.856 s | 5.723 s |
| Long day | 8.119 s | 7.681 s |
| Cookie | 7.102 s | 7.332 s |
| Median | 7.102 s | 7.332 s |

The median of paired savings was approximately 0.03 s. The two modes had the same median audio duration (3.53 s). The longest reply shortened from 8.18 s to 5.10 s. Both remembered blue after the tea turn, spoke their exact saved replies, and reported zero underruns across all ten replies. The prompt request for one short sentence was advisory. The model sometimes replied in two sentences.

This change is available as an opt-in reply style. The comparison showed no meaningful onset improvement and neither mode met the two-second goal. The endpoint alone took 1.20 s and Sopro needed roughly another 2 s to deliver first PCM after receiving text. A press-and-release voice path can remove the fixed endpoint wait for an explicit turn. Streaming or faster synthesis would still be needed to approach the live target with this voice. Live capture is pending.

## Verification

- Built the full Python 3.12 app in the Phase 2 worktree using Gradle `--offline --no-daemon --max-workers=2 :app:assembleDebug`. Exit 0. Test APK SHA-256 `46519191bb3a2481b872e21c92d09d2ad9b0c3598c93aaf915ff7c270922684f`.
- From `/mnt/data/Companion/recovery/phase_phone_06`, ran `bash build-driver.sh`, `bash with-awake-phone.sh python3 -B stage.py` and `bash with-awake-phone.sh python3 -B run_device.py`. All exited 0. The launcher verified phone-loopback use, matching transcriptions between modes, saved-text parity, the local fast path, empty USB forwarding lists, and test APK and model cleanup.
- From the repository, ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_chat_completed_turn.py tests/test_fast_local_chat.py tests/test_voice_context.py tests/test_voice_brain.py tests/test_chat_preflight_routing.py tests/test_android_embedded_shell.py tests/test_notes_chat.py` with a disposable `DATA_DIR`. Exit 0, 72 passed and one optional live Ollama test skipped.
- Changed `app.py`, `core.py`, `tests/test_chat_completed_turn.py` and project records. Pre-edit copies and scratch harness files are in the phase recovery directory. [Raw device measurements](../verification/phase_phone_06/motorola-spoken-reply.json).

Next phase: prototype explicit push-to-talk release in the phone app, with a real Motorola microphone test and timing from button release to first sound. Preserve the approved voice.
