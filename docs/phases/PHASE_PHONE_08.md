# Phone-first phase 8 — Paired short-utterance recognition on Motorola

Starting checkpoint: `51ef8ee`.

The disposable push-to-talk APK and approved Sopro voice are unchanged. Two resident instances of the same Android Whisper.cpp worker decode identical 16 kHz mono clips with `tiny.en` and `base.en`. The first decoder alternates across phrases. The comparison scores normalized English words against the prompted reference using word edit distance, ignoring punctuation and case. Only scores and timings go into the report.

The three prerecorded controls bypass chat and leave app history empty. The live microphone clips are scored against the same three references. For live turns the test sends base.en's transcript to the app, with tiny.en available if base.en produces no transcript. Both decodes finish before chat. The release-to-speaker measurements therefore include the overhead of the comparison. Audio and recognition stay on the Motorola.

## Results

| Input | Tiny exact | Base exact | Tiny median decode | Base median decode |
| --- | ---: | ---: | ---: | ---: |
| Three prerecorded phrases | 3/3 | 2/3 | 0.344 s | 0.548 s |
| Three live microphone phrases | 3/3 | 3/3 | 0.348 s | 0.587 s |

Both models recognized all 16 prompted live words. Tiny made zero word errors on the prerecorded phrases and Base made one. Keep Tiny for the next prototype. This sample covers three short phrases from one speaker in one session. The missed live words from Phase 7 did not recur. Broader reliability remains unmeasured.

The owner heard all three replies on the Motorola. Estimated onset was 9.791 s, 5.127 s and 5.204 s from release, with zero underruns in all three. Setup warmed transcription and synthesis. The first live turn paid the first app chat generation cost. These figures include both decoders and are not a matched estimate against the single-decoder Phase 7 test.

## Verification and handoff

- Downloaded the upstream preconverted `ggml-base.en.bin` and verified the published SHA-1 `137c40403d78fd54d454da0f9bd998f78703390c`. The local SHA-256 is `a03779c86df3323075f5e796cb2ce5029f00ec8869eee3fdfb897afe36c6d002`. [Whisper.cpp model list](https://github.com/ggml-org/whisper.cpp/blob/master/models/README.md#available-models)
- From `/mnt/data/Companion/recovery/phase_phone_08`, ran `bash build-driver.sh`, `bash with-awake-phone.sh python3 -B stage.py` and `bash with-awake-phone.sh python3 -B run_device.py`. All exited 0. The launcher reused the Phase 7 APK and verified cleanup, empty forwarding, silent-input rejection and nonce validation. Scratch harness sources and logs are there.
- From the repo, ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_chat_completed_turn.py tests/test_voice_input.py tests/test_voice_sopro_live.py tests/test_voice_context.py tests/test_voice_playback_diagnostics.py` with a disposable `DATA_DIR`. Exit 0, 74 passed and six skipped.
- Tracked changes cover project records and [sanitized device evidence](../verification/phase_phone_08/motorola-recognition.json). No live audio or transcript is retained.

Next phase: use one Tiny decoder and warm the embedded chat path when the user opens the voice controls. Measure the first reply separately from later turns and preserve the approved Sopro voice.
