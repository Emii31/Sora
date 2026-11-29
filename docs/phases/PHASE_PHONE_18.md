# Phone-first phase 18 — Microphone permissions and interruptions

Starting checkpoint `43becc3`.

Qualify denial feedback and capture cancellation in the installed Motorola debug app. The device harness revokes microphone permission, opens the Android permission prompt, taps Deny and checks the app's feedback. It restores the original microphone permission after this check.

The next cases start a short capture and interrupt it with Home or screen-off. The harness checks that the runtime session marker is retired, reopening creates a fresh session, and saved conversation is identical before and after every case. No spoken input is needed for these cancellation cases.

## Result and fix

The Motorola passed all three cases. Denial showed the permission guidance and left chat unchanged. Home and screen-off during capture retired the voice session. Reopening created fresh sessions, and the exact existing ten-message history matched throughout. Microphone permission was restored after the check.

Fixed a UI race where normal runtime readiness could overwrite denial feedback. The activity now retains the denial state for its later ready message. Device automation initially needed corrections for XML element detection and Android's denial-button label. The final script completed all cases.

## Verification

Built and installed the updated debug APK with the existing offline Python 3.12 Gradle toolchain, exit 0. Ran `bash ../phase_phone_12/with-awake-phone.sh python3 -B check_interruptions.py` in `/mnt/data/Companion/recovery/phase_phone_18`, final exit 0. [Sanitized device evidence](../verification/phase_phone_18/motorola-permissions-interruptions.json)

Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_android_embedded_shell.py tests/test_local_single_device_mode.py tests/test_voice_input.py` with a disposable `DATA_DIR`. 74 tests passed and six optional tests skipped. The updated app remains installed.

Next daily-use slice is reviewing and correcting saved core memory from the phone with explicit owner edits.
