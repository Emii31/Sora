# Phone-first phase 15 — Sentence overlap qualification

Starting checkpoint `a89292d`.

The debug-only experiment streams a fixed two-sentence response directly from local Qwen and starts Sopro after the first sentence boundary. The comparison waits for the same complete response before starting whole-reply synthesis. Three fixed texts rotate mode order. Each accepted trial must generate exactly the fixture text.

The test records onset, underruns and the time from the first segment's final frame to speech in the second segment. This experiment bypasses the app account chat path and leaves normal conversation behavior at the qualified 500 ms whole-reply setting. The microphone stays closed.

## Results and decision

The first pass included startup work and stopped when the second fixed fixture failed validation. Repeated the test with the Motorola awake and warmed. The complete first fixed fixture produced these matched readings.

| Mode | Ready prompt to estimated speaker onset | Gap between segments | Underruns |
| --- | ---: | ---: | ---: |
| Whole reply | 2.679 s | Single stream | 0 |
| Sentence overlap | 2.787 s | 2.140 s | 0 |

Reject this tested sentence overlap approach for the normal voice path. It provided no earlier onset in the warmed pair and introduced a long pause. The second fixture returned HTTP 502 through the test validation path. Only the first fixed reply qualified in both modes. The test cannot establish performance across varied natural replies.

Restored the production bridge source to the starting checkpoint. The experimental source, native bundle and scratch APK remain in the recovery directory. The installed experiment APK preserves ordinary chat behavior but has the temporary test route. Restored the qualified Phase 14 APK using an in-place install, exit 0.

## Verification

- Built and installed the experiment debug APK with the offline Gradle toolchain, exit 0.
- Ran `overlap_test.py` and then `bash with-awake-phone.sh python3 -B overlap_test.py` in `/mnt/data/Companion/recovery/phase_phone_15`. Both exited 1 on the second fixture. The first fixture's complete paired results are saved as [warm trial evidence](../verification/phase_phone_15/warm-pair.json).
- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_voice_sentences.py tests/test_voice_sopro_live.py tests/test_voice_playback_diagnostics.py` in a disposable `DATA_DIR`. All 29 tests passed.

The next latency investigation should target faster model execution or earlier transcription while retaining a single continuous synthesis request per reply.
