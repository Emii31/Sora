# Phone-first phase 16 — Voice recovery for daily use

Starting checkpoint `6176347`.

Following the owner's decision to move on from voice tuning, this phase improves recovery in the installed Android debug app. A Restart voice button closes the current runtime and queues a new session. Startup failures release the failed runtime and enable retry. The microphone permission result gives explicit instructions for starting a fresh press or allowing access through Android settings.

The device check compares the exact saved chat history before and after a button restart and a force-stop/reopen. The optional debug model bundle and the installed private model pack remain prerequisites for this build.

## Verification and result

On the Motorola, Restart voice created a new session. Force-stop followed by reopening also created a new session. The exact existing history, containing ten messages, matched before and after both operations. The app used no ADB forwarding. The microphone permission-denial message compiled successfully and awaits an interactive denial check.

Built the APK with the existing offline Python 3.12 Gradle toolchain, exit 0, and updated it in place. APK SHA-256 `920bee8d0b5dbb87bf95e678c86b9171bd966c5c4237c7167bb7607ac4a3711c`. The first automatic build approval timed out and the retry succeeded. The first device run was interrupted when another app became foreground. After the owner confirmed readiness, `bash ../phase_phone_12/with-awake-phone.sh python3 -B verify_recovery.py` in `/mnt/data/Companion/recovery/phase_phone_16` exited 0. [Device evidence](../verification/phase_phone_16/motorola-recovery.json)

Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_android_embedded_shell.py tests/test_local_single_device_mode.py tests/test_chat_completed_turn.py` with a disposable `DATA_DIR`. All 41 tests passed. The updated debug app remains installed with its model pack and local conversation.

This is the first daily-use reliability slice. A conversation view, practical memory review and broader permission and interruption testing remain open.
