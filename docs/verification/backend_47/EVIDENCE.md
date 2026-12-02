# Phase 47 verification

`PYTHONPATH=. .venv/bin/python -m pytest tests/test_voice_task_commands.py tests/test_chat_completed_turn.py tests/test_notes_chat.py tests/test_reminders_api.py tests/test_phone_voice_task_qualification.py -q` — exit 0, 36 passed.

Offline Gradle: `:app:assembleDebug :app:assembleDebugAndroidTest :app:testDebugUnitTest`, isolated Python 3.12, Java 21, `-PsoraLive2d=false`, no external voice libraries needed for this disposable route test. Exit 0, 2m 18s; 26 unit cases, zero failures/errors/skips.

`PYTHONPATH=. .venv/bin/python scripts/qualify_phone_voice_tasks.py --apk <frozen standard APK> --test-apk <frozen test APK> --aapt <SDK aapt> --raw-logs <external recovery/backend_47/device> --output docs/verification/backend_47/motorola_voice_tasks.json` — exit 0, real device `OK (1 test)`, 2.734s instrumentation. Uses port 15047 and a separate synthetic account. Installed voice app is neither stopped nor updated. Full canonical checks are in motorola_voice_tasks.json. Test packages and detached shell log removed; external synthetic raw logs retained for audit.

This checks actual embedded route/store behavior and the unchanged native bridge's reply-ID contract. It does not record microphone input, play audio, measure live latency or prove reminder notification delivery. Phase 47 source is not yet promoted to the daily app.
