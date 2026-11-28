# Phone-first phase 12 — Install the offline voice models on Android

Starting checkpoint: `56ec9f6`.

The optional debug app exposes a **Sora Voice Test** launcher entry. **Import offline models** opens Android's document picker. The importer checks each entry against the approved model pack manifest before publishing the whole pack in private app storage. The reference voice and Sopro synthesis settings are the same as the preceding phase. [Android document picker](https://developer.android.com/training/data-storage/shared/documents-files#open-file)

The debug setup uses the existing local-account API and configures the bundled loopback chat provider if the account has no competing configured provider. The app starts its own workers and primes one Sopro request without opening the speaker. It also keeps the existing chat prompt warmup. The app still requires an optional native debug bundle. The repository contains the model manifest, with the weights distributed separately.

## Verification so far

- Built the optional debug APK with Gradle `--offline --no-daemon --max-workers=2 -PsoraDebugVoiceLibs=/mnt/data/Companion/recovery/phase_phone_12/jni :app:assembleDebug`, exit 0. APK SHA-256 `58ed9392e6f6d4f2a405996efa35e8cc259f7f4f55a076bf403b67e9146d009b`.
- Verified all ten entries of the 1,698,694,523-byte ZIP against the app's pinned file sizes and SHA-256 digests. ZIP SHA-256 `00448f07a9d62932dca7f21cbe9f431423bd89b47373f1891b934a33c52f42cc`.
- On the Motorola, selected a deliberately invalid archive through Android's picker. The app rejected it and published no model directory.
- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_android_embedded_shell.py tests/test_chat_completed_turn.py tests/test_owner_ai_config.py tests/test_local_single_device_mode.py tests/test_voice_context.py` with a disposable `DATA_DIR`. All 65 tests passed.
- APK, ZIP, setup logs and the disconnected-test collector are in `/mnt/data/Companion/recovery/phase_phone_12`.
- The Motorola imported the approved archive through the picker, created its local profile, and reached voice-ready state. Chat warmup returned HTTP 200.
- The host observed the USB disconnect and reconnect. The owner confirmed hearing Sora with the cable unplugged. The collector expected exactly one turn and exited 1 when the bridge log contained two. The per-turn power marker was unavailable after reconnect. The two reply timings are therefore reported together.
- Both microphone turns matched the prompted phrase exactly and played without underruns. Release to speaker onset was 3.76–3.98 seconds. Sopro's silent warmup took 5.55 seconds at startup. The subsequent first-PCM readings were 1.60–1.70 seconds. These are different utterances and do not constitute a matched speed comparison with phase 11. The two-second target remains open. [Sanitized device evidence](../verification/phase_phone_12/motorola-usb-disconnected-voice.json).
- The test build and locally installed model pack remain on the Motorola for continued use. The archive and test scripts are available in the recovery directory.

For the next phase, capture enough on-device timing information to associate each reply with its power state and measure the remaining delay across a matched set of real voice turns.
