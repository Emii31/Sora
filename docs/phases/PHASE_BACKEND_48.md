# Phase 48 — Useful explicit spoken task phrases

2026-12-03. Status: implemented and source/device/promotion verified; owner live dictation acceptance pending. Baseline: b668b97fcea0a0be981c20e0083ee101092972a6.

Add bounded spoken note save/list/read phrases, explicit reminder timezone setup and relative minute/hour reminders through the existing account stores. No model guesses, note deletion by guessed title, automatic timezone inference or implicit skill approval. Duplicate note titles require review. Preserve exact content, existing typed commands, authorization and completed-voice reply protocol. Relative schedules retain existing minute precision and round upward, never early.

Qualify source and disposable embedded phone routes, then prepare one combined Phase 47/48 in-place update with unchanged native voice/model bytes and verified private backup. No final visual redesign, peer/sync work or voice auditions. Reminder scheduling is distinct from native background notification delivery.

## Source and device checkpoint

76 focused tests passed, including exact note body preservation, duplicate-title refusal, account-scoped parameterized lookup, no nested execution of note content, negated/mentioned commands excluded, explicit timezone validation, relative duration bounds and actual elapsed-time behavior over a repeated DST hour. Read-title resolution is exact with SQLite ASCII case insensitivity, not fuzzy matching. Natural read phrases allow one terminal sentence-punctuation mark; use the exact ID for unusual/duplicate titles.

Real Motorola embedded HTTP qualification passed on separate loopback port 15047. Verified spoken note save/read/list, explicit Asia/Dhaka setup (including two-word ASR spelling) and relative reminder creation. Synthetic test apps/log removed; approved app was not stopped or modified. Final disposable build passed in 1m 58s and packaged Python sources matched the reviewed working files exactly.

Found the approved native bridge limits a single audio turn to 30 seconds. Long task replies now announce a bounded preview; underlying note content/full result stays intact and task failure remains explicit. A text-length bound does not establish a measured speech duration guarantee. No native voice binary/model/seed/tuning change and no actual microphone/audio test in the synthetic qualification. Daily-app candidate build and guarded promotion are in progress.

## Installed checkpoint

Candidate build passed in 2m 2s. Same-package/signer in-place install succeeded only after a fresh verified full private backup. All 28 native libraries/model manifest unchanged; persistent private data matched immediately after install and history/core matched after startup. Voice bridge ready after normal warmup. No uninstall, data clear or peer connection. Candidate SHA256: 15a07fcb4515faa0b41c6c48cd55a8bb65b5d1263b602f36deace5d692df7f89. Previous installed APK remains at recovery/backend_46/memory-editor-candidate.apk; new APK at recovery/backend_48/artifacts/spoken-task-candidate.apk.

After startup, the owner was using another app. Do not repeatedly take foreground or activate the microphone; a live Hold to talk note save/read question is pending. Initial post-install UI automation could not parse a hierarchy; it does not establish a task/UI failure. No owner dictation pass is claimed. Usage: docs/PHONE_TASKS.md. After acceptance, next Phase 49 is explicit native background-reminder controls/delivery in the daily voice app; scheduling alone is not notification delivery. Final visual design, Wi-Fi and multi-device remain deferred.

## Acceptance closed through repair

The initial live attempts failed and were diagnosed in [Phase 48 repair](PHASE_BACKEND_48_REPAIR.md). Small recognition weights and field-punctuation handling were qualified; actual phone save and owner-confirmed read-back now pass with real task IDs. Diagnostic recording deleted. See that repair record for exact evidence, preserved data/voice checks and the current Phase 49 handoff; earlier pending statuses above are historical.
