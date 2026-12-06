# Phase 61 — Spoken reminder review and cancellation

Status: verified implementation, synthetic phone qualification and guarded deployment; owner live reminder acceptance pending. Baseline b3f4819b73ec7848a48b31746b90ad334c3287cf, published to origin.

Owner accepted both skill-list and ordinary live conversation turns as clear and prompt after Phase 60. This is acceptance of those turns, not an all-day or every-question performance guarantee.

Add explicit voice-only listing, read-by-title and cancel-by-title using account-local storage. Match exact titles (ASCII case-insensitive, no fuzzy matching), refuse duplicate or punctuation-ambiguous matches, keep delivery/cancellation transactional and existing revision APIs intact. No cancellation of real owner reminders in qualification. Final design and voice tuning remain deferred.

## Implemented behavior

- `spoken_reminders.py` handles completed-voice “Show/List my reminders”, “Read/Show my reminder titled …” and “Cancel my reminder titled …”. Existing typed chat and older note/phone/reminder dispatch stay unchanged.
- Upcoming/overdue active schedules are bounded to five; “more reminders” notice precedes speech-preview truncation. No internal ID/revision is spoken.
- `ReminderStore` title lookup checks all history inside its existing immediate transaction, uses parameterized exact/ASCII-case-insensitive matching, and refuses duplicate or ASR-punctuation-ambiguous titles. No fuzzy name matching. Read returns current state; cancellation is idempotent for an already cancelled unique row and refuses delivered reminders. Existing ID/revision APIs and lease invalidation remain intact.
- Python verification: `PYTHONPATH=. .venv/bin/python -m pytest tests/test_spoken_reminders.py tests/test_reminders.py tests/test_reminders_api.py tests/test_android_reminder_delivery.py tests/test_phone_voice_task_qualification.py tests/test_spoken_tasks.py tests/test_voice_task_commands.py tests/test_spoken_skills.py -q --tb=short`: exit 0, 104 passed. An earlier new assertion exposed truncated pagination copy; it was corrected by placing the notice first and rerun successfully.
- Device test extends the existing isolated-port synthetic voice-task qualification, preserving every earlier assertion and adding list/read/cancel, duplicate refusal and idempotent-repeat checks. Actual-device run and daily packaging remain pending until recorded below.

The initial physical qualifier cleaned up its disposable apps after a new test assertion incorrectly required optional task_reply on a successful response. The test was corrected to assert the real reply and structured reminder list, preserving all existing assertions. No daily update was applied from that failed qualification. Corrected rerun is mandatory before promotion.


## 2026-12-06 — Phase 61 final deployment verified

Final Python suite: 105 passed, exit 0, across spoken_reminders, reminders, reminders_api, android_reminder_delivery, phone_voice_task_qualification, spoken_tasks, voice_task_commands and spoken_skills. All older assertions retained. A newly added roundtrip regression reproduced a saved-title terminal punctuation mismatch; final lookup folds terminal ASCII sentence punctuation on both stored/request titles for comparison only, never rewrites stored text, rejects punctuation-only lookup and refuses every folded-title collision. The strengthened real Motorola synthetic qualification passed on port 15047, including saved-title punctuation, duplicate cancellation refusal, idempotent repeat and exact history replies; temporary apps removed and owner data/audio/models unused by qualification.

Offline standard app/test build exit 0 (3m); final daily build exit 0 (4m7s). Final daily APK ce992ab209a5bcb4e89e0ab05ae24730bbf8535fc9ed612376ab188820db4fcb passed default strict validation against the earlier a6ae1f3f deployment: all 32 native libraries, voice/ASR/wake assets and model manifests identical, same package/signer, no exception. The earlier a6ae1f3f guarded deployment also preserved data, but remains superseded because the additional punctuation regression was found before acceptance. Both restore points and receipts were retained.

Final guarded updater exit 0 with a fresh checksum-verified complete private backup, immediate private-data equality and account/history/core-memory snapshot equality after install. Separate read-only audit confirms installed digest, preserved profile/authentication and byte-identical reminder preferences, reminders paused, no running background voice service or microphone app-op. No automatic listening, owner reminder cancellation, backup deletion or final UI redesign. Evidence: docs/verification/backend_61/punctuation_repair/. Root backend_61 receipts describe the superseded first candidate, not the final install. Private archives/artifacts/logs stay outside Git under the existing backup parent and recovery/backend_61.

Owner Phase 60 real skill-list/conversation acceptance is preserved as clear/prompt. Phase 61 actual speech save/read/cancel check has been requested and remains pending; do not substitute synthetic text qualification for human ASR acceptance. Current handoff: docs/HANDOFF_PHONE.md.
