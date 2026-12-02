# Phase 47 — Speak existing phone-local task results

2026-12-03. Status: verified in source and disposable Android build. Baseline: 4d4735aa6859264a4dba97d535c3132178e098fc.

The approved native bridge posts a completed voice turn to /api/chat and expects msg_id, then polls saved history for msg_id_reply. Existing note/reminder commands return immediate JSON without that ID, so task execution can succeed while voice playback fails. Connect only completed voice note/reminder responses to the existing atomic voice exchange store. Preserve ordinary typed command schemas/statuses and all command authorization/validation. Do not change native voice binaries, model settings, final UI, Wi-Fi or multi-device scope.

Verify successful and invalid task replies through the real authenticated Flask routes with synthetic accounts, exact persisted reply IDs, no model calls and no cross-account access. Keep task execution single-attempt; a failed history write must not re-execute it or claim it was undone. Physical promotion is separate from source verification and must retain the Phase 46 backup controls.

## Final result

36 backend/qualifier tests passed. Offline build passed in 2m 18s with 26 Android units passing. One actual Motorola instrumentation case passed through embedded Python/real HTTP on separate loopback port 15047: note save/read, invalid note error, timezone setting and natural tomorrow reminder, with exact saved reply IDs/text matching the unchanged native bridge. Only synthetic accounts; no microphone or speech/model use. Test packages/log removed, approved daily app not stopped and APK unchanged.

Successful and validation-error task replies now acknowledge the completed voice exchange with msg_id and original task_status; 401/403 remain denied. Ordinary typed schemas/statuses/history behavior stay unchanged. Task and history persistence remain separate transactions: a failed chat write returns 503 and never automatically re-executes the task. No exactly-once retry or spoken notification-delivery claim. Existing /note syntax is still awkward to speak, addressed next in phase 48. Daily phone app promotion remains pending.

Evidence: docs/verification/backend_47. Native test/source/runtime use no approved voice changes. Owner private account was not accessed in this phase.
