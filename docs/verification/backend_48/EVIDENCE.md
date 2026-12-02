# Phase 48 evidence

`PYTHONPATH=. .venv/bin/python -m pytest tests/test_spoken_tasks.py tests/test_voice_task_commands.py tests/test_chat_completed_turn.py tests/test_notes_chat.py tests/test_reminders.py tests/test_reminders_api.py tests/test_phone_voice_task_qualification.py -q` — exit 0, 76 passed. Canonical output: test_results.txt.

Final disposable Gradle build: offline isolated Python 3.12/Java 21, `-PsoraLive2d=false :app:assembleDebug :app:assembleDebugAndroidTest` — exit 0, 1m 58s. Rebuilt after the preview changes rather than test an earlier intermediate package. All six changed backend modules' packaged source bytes matched the reviewed source; packaged_source.json.

`scripts/qualify_phone_voice_tasks.py` with frozen standard-package APKs — exit 0. Real Motorola HTTP test on separate loopback port 15047 passed spoken note save/read/list, explicit timezone setup and relative reminder creation. Exact reply IDs match the unchanged native bridge. Synthetic test packages/log removed; approved app not stopped/modified; no actual microphone/model/audio use. Canonical report: motorola_spoken_tasks.json.

Daily-app candidate built offline in 2m 2s with same package and approved native libraries. Packaged reviewed source checked separately in candidate_source.json. Guarded private backup/in-place promotion is in progress; do not claim installed daily-app behavior from the disposable test alone. Backups, rollback APKs and build/raw logs remain outside Git in recovery/backend_48 and the protected home backup folder.

Scope limits: explicit supported phrases only; no broad natural-language intent engine, automatic timezone inference or notification-delivery guarantee. Relative reminders use minute precision, rounding upward and deriving fold from the actual elapsed-time instant. Natural title lookup is exact (ASCII case insensitive), rejects duplicates and permits terminal sentence punctuation. Long speech is an announced bounded preview, preserving complete note content; a text bound is not a measured audio-duration guarantee. Owner live dictation acceptance remains pending.

Guarded promotion subsequently exited 0: promotion_result.json verifies same package/signer, 28 approved native libraries/model manifest identical, full private backup before install, exact stopped-app private-data checksum immediately after install, matching last 200 API history entries and core blocks after startup, and ready local voice bridge. No uninstall/data clear, Wi-Fi/peer or microphone test. Personal data, credentials and snapshot hashes remain only in protected home backups; no personal contents were committed.

Post-install read-only readiness automation encountered a hierarchy parse failure. Foreground inspection then showed the owner in another app; this is not evidence of a failed Sora task. Owner is asked to open Sora and perform note save/read through Hold to talk. Until that reply, do not claim real microphone recognition or new speech playback success.
