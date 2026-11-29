# Phone-first phase 17 — Conversation and memory review

Starting checkpoint `40055c2`.

The Android debug voice screen offers Conversation and Memory buttons. Conversation shows the latest 200 saved messages, their roles and timestamps. Memory displays the current account's core notes about the user and the relationship. Both views fetch existing authenticated loopback APIs and render plain selectable text in a scrollable dialog.

Opening a view cancels an active capture. The view dismisses an in-flight result if the account credential changes. No new memory writes are introduced.

## Verification and result

On the Motorola, opened both dialogs and compared their complete text to the authenticated account API responses. Conversation matched the saved messages and Memory matched the current core blocks. The account's existing ten messages matched exactly before and after viewing. The test report records checks and counts only. [Device evidence](../verification/phase_phone_17/motorola-saved-views.json)

Built and installed the optional Python 3.12 debug APK using the existing offline Gradle toolchain. The build and in-place installation succeeded. Ran `bash ../phase_phone_12/with-awake-phone.sh python3 -B verify_views.py` in `/mnt/data/Companion/recovery/phase_phone_17`, exit 0. The script removed its temporary UI dump after each inspection.

Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_android_embedded_shell.py tests/test_shared_memory_backend.py tests/test_core_memory_limits.py` with a disposable `DATA_DIR`. All 18 tests passed. The updated app remains installed with its private model data and conversation.

This checkpoint covers reviewing saved conversation and core memory. Memory correction and the pending microphone denial/interruption checks remain for subsequent daily-use work.
