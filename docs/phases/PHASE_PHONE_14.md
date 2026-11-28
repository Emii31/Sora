# Phone-first phase 14 — Matched Android playback buffers

Starting checkpoint `bd2060a`.

Compare 750, 500 and 250 ms initial PCM buffers using three fixed reply texts and seed 9000. The experiment rotates buffer order between fixtures and checks identical synthesized PCM fingerprints within each fixture. All replies use the approved Sopro voice. The phone records speaker onset and AAudio underruns. Recognition and chat generation are outside this playback measurement.

The optional debug bridge has a nonce-authenticated playback test route with a fixed phrase list and three permitted buffer values. Normal voice turns continue using 750 ms during qualification.

## Playback qualification

The initial nine-request pass completed with zero underruns. Its first trial included startup cost. Repeated all nine requests with the system warm. The warm pass produced identical PCM fingerprints within each phrase and zero underruns for every buffer.

| Initial buffer | Median ready-text request to speaker | Median first PCM to speaker |
| --- | ---: | ---: |
| 750 ms | 2.419 s | 0.775 s |
| 500 ms | 1.794 s | 0.154 s |
| 250 ms | 1.778 s | 0.148 s |

Selected 500 ms for the debug voice pipeline. The smaller 250 ms choice provided little additional benefit in these samples. The selection covers three short fixed replies. Long replies and sustained conversation still need wider continuity testing.

## Verification

Built the native bridge with `bash build-driver.sh` in `/mnt/data/Companion/recovery/phase_phone_14`. Ran `python3 -B playback_test.py` twice on the installed Motorola APK. Both exited 0, with identical waveform fingerprints across each fixture's three buffer choices.

Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_voice_playback_diagnostics.py tests/test_voice_sopro_live.py tests/test_android_embedded_shell.py` using a disposable `DATA_DIR`. All 20 tests passed. Scratch scripts and the first-pass results are in the phase recovery directory.

The final APK was built with Gradle's offline assembleDebug task and installed in place. SHA-256 `3aafc4b933530a5aaf546ad0f3316aa4933f1fe9fe05fa267750d50e53a4eb01`. The owner confirmed a clear live reply with the same voice feel. The microphone phrase was recognized exactly. Release to estimated speaker onset was 3.532 seconds with zero underruns. First PCM to speaker was 0.213 seconds. This single live turn still exceeds two seconds. [Live evidence](../verification/phase_phone_14/live-reply.json)

Next candidate is overlap between chat generation and synthesis, with complete spoken content and continuity checked against the current whole-reply path.
