# Phone-first phase 4 — Completed Android chat turns

Status: verified on the Motorola. Starting checkpoint: `a7d067b`.

An authenticated local-only embedded Android client can send `{"text":"…","turn_complete":true}` to `POST /api/chat` to skip the 1.5-second quiet timer. The server enforces asynchronous JSON text and loopback scope. The existing acknowledgement and history endpoint still work. A turn arriving during generation waits for that worker, and a newer ordinary message keeps its normal quiet period. This phase adds the API capability for a future voice client.

## Motorola measurement

The temporary Python 3.12 debug APK used Qwen2.5 1.5B Instruct on the phone through llama.cpp b11960 with four threads and a 2048-token context. No ADB forward or reverse mapping was used. Four matched pairs alternated which mode ran first. Each turn started with empty chat history and an equivalent warmed inference prefix. Within each pair the prompt and saved reply were identical.

| Mode | Median dispatch to saved reply |
| --- | ---: |
| Ordinary batching | 2.194 s |
| Explicit completed turn | 0.653 s |

The median of the four paired savings was 1.455 seconds. Timing includes the benchmark's device dispatch and polling. Prompts asked for very short text replies. Microphone capture, transcription, natural-length replies, synthesis and playback were outside this measurement. The temporary APK, model copy, and inference service were removed from the phone afterward.

## Verification and recovery

- In the full Android build worktree, ran Gradle `--offline --no-daemon --max-workers=2 :app:assembleDebug` with JDK 21 and the Phase 2 Python 3.12 toolchain. Exit 0. APK SHA-256 `fa79671e86082f0a0abffd69b22ecbccc33789dc30a5488f071d86b9bfb7dfda`.
- Under `/mnt/data/Companion/recovery/phase_phone_04`, ran `/mnt/data/Companion/Miru/.venv/bin/python -B verify_completed_turn.py`. Exit 0. See [raw device timings](../verification/phase_phone_04/motorola-completed-turn.json).
- In the repo, ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_chat_completed_turn.py tests/test_chat_device_id.py tests/test_emotion_device_tagging.py tests/test_android_embedded_shell.py tests/test_local_single_device_mode.py tests/test_chat_preflight_routing.py tests/test_notes_chat.py tests/test_phone_drafts.py` with a disposable `DATA_DIR`. Exit 0, 71 passed, five legacy pytest return-value warnings.
- Ran `pytest -q tests/test_csm_safety_net.py` with preflight stubbed on both the starting `core.py` and the working version. Both returned exit 1 with four passes and the same two assertions expecting older Chinese fallback text.
- Changes cover `app.py`, `core.py`, `tests/test_chat_completed_turn.py`, project records, and device timing evidence. Pre-edit copies are in `/mnt/data/Companion/recovery/phase_phone_04/before`.

Next phase: connect completed turns to the phone voice path and measure realistic spoken replies from end of speech to first sound on the Motorola.
