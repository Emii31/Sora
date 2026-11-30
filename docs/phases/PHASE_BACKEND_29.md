# Backend phase 29 — Persistent one-shot reminders

Starting checkpoint: `bbe8dd6522a28001f14bea4699e929a71b8151d5`. Date: 2026-11-30.

## Implementation

- Added account-local SQLite schedules with explicit IANA timezone/UTC storage, DST validation, revision-checked edits/cancellation, pagination and private files.
- Linked schedules optionally reference existing unfinished commitment IDs. Completion/deletion suppresses claim/ack without rewriting commitment files. Standalone schedules remain available.
- Added authenticated reminder API and existing paired-phone permission entries. Account isolation and transport-only role restrictions are preserved. Bodies are bounded; error details and lease hashes are not disclosed.
- Added deterministic chat commands and a bounded natural-language today/tomorrow AM/PM form. Saved timezone is required; unclear instructions return clarification. Added the existing registry's manage_reminders tool using the same store. Fast-mode explicit commands do not depend on LLM tools.
- Added transactional 60-second delivery leases, stable delivery IDs, consumer-bound acknowledgements and terminal states. Expired work can recover after process restart; acknowledged work does not repeat. Future native consumers must deduplicate delivery IDs because delivery is at least once.

## Verification

Selected regression and exact commands/results are recorded in `docs/verification/backend_29/EVIDENCE.md`. New tests cover UTC/timezone handling, DST gaps/folds, persistence, concurrency, stale edits/leases, cancellation, missed deadlines, completed commitment suppression, account isolation, paired-phone revocation, no-model chat commands, timezone-relative dates and tool integration.

The disposable HTTP qualifier starts real independent backend processes with a fixture-only clock. It creates a reminder through authenticated chat, restarts before delivery, reclaims an expired lease after another restart, rejects a stale acknowledgement, acknowledges idempotently and verifies no repeat after another process restart. No production clock override was added. Only sanitized results are saved.

## Limits and handoff

This is the reminder backend and delivery boundary, not completed phone notifications. No Android app, approved voice, 3D/island design, background service or real phone alarm was changed. Existing proactive care and legacy reminder JSON are not replaced. Recurrence/snooze and reminder replica sync are outside this phase. Native consumer deduplication, Android scheduling/permission behavior and physical phone delivery remain for integration. See `docs/REMINDERS.md` for the contract and examples.

Next relevant work: connect due reminders to a phone notification consumer during native functionality integration, without redesigning the final app. No next phase started. Publication requires working origin HTTPS authentication.

### Final results

Selected regression: 115 passed, 1 optional live-model test skipped, exit 0. Real HTTP/process qualifier exited 0. Python compilation, CLI help, whitespace and targeted credential checks passed. Publication is pending normal origin authentication.

### Phase 29 publication result

Implementation checkpoint 2fd03ee is committed locally. GIT_TERMINAL_PROMPT=0 git push origin main exited 128 because GitHub HTTPS authentication is unavailable with terminal prompts disabled. No successful publication or matching remote hash claimed. Upstream untouched; no exposed conversation token used.
