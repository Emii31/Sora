# Phase 57 — Reviewed input execution and stable retries

Status: implemented awaiting foreground UI verification. Backend/native execution and persistence verified on Motorola. Baseline 2b6ac34ff1785e738dcd2db982f7609d72c0fdf3. Continue under explicit sequential authorization. Phase 55 voice acceptance and Phase 56 foreground review remain pending; phone locked/asleep.

Add side-effect-free preview of exact owner checklist input, then native exact-input confirmation and one durable invocation UUID saved atomically before any note run. Reuse the existing approved declarative executor and its transactional note ledger; retries must preserve original IDs/content and respect edits/deletion/disable/account changes. No arbitrary code/model downloads, automatic approval, microphone, speaker, real-owner data tests or final visual design. Qualify screen-free components with synthetic accounts; retain unlocked UI acceptance as pending.


## 2026-12-06 — Phase 57 execution implementation ready for restart qualification

Added local-owner POST skill preview-input for approved/enabled supported skills. It returns exact UTF-8 input SHA256, formatted output and declared note effect without writing notes or run receipts. Ten new preview tests plus existing skill/qualifier suites: 60 passed. Native SkillInvocation preserves exact Unicode/whitespace, enforces supported input bounds and a canonical UUID; SkillInvocationStore atomically saves one account-bound app-private retry record before execution, never silently overwrites another request, and stores only a bounded receipt. This is app-private storage, not an additional encryption claim. Existing server note ledger remains authoritative.

Native controls preview the actual input and formatted result before explicit run confirmation, retain the same pending request after failure/restart, and provide an explicit warned discard that does not claim to undo/cancel server work. Replayed owner-edited notes are not overwritten; deleted-note outcomes are distinguished from creation. Formatting-only skills omit the server note request_id. Account changes stop local input access; old-profile callbacks are suppressed. No automatic retry, skill download or model inference.

Initial Android build/unit checks passed (54 tests). Preparing screen-free two-process device qualification with a real synthetic saved note, simulated lost acknowledgement, interrupted AtomicFile write, restart, same-UUID retry, edit/deletion preservation and disabled/account refusal. All foreground UI acceptance remains pending while the phone sleeps; no daily promotion of the new controls.


## 2026-12-06 — Phase 57 source/execution checkpoint

54 JVM and 60 Python tests passed. Real Motorola execution qualification passed two distinct processes, with synthetic notes only and no Activity, microphone, speaker or daily APK/data change. It verified: input preview has no note effect; request persisted before execution; another pending request cannot overwrite it; actual PID change; interrupted AtomicFile write recovery; original UUID returns one note; owner edits preserved; completed receipt persists; disabled replay refused; deleted note not recreated; wrong-request discard refused; changed account blocks saved input. The lost acknowledgement was simulated after an actual successful server write, not a measured real network outage.

Commands: cached Gradle `-PsoraLive2d=false :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` and final instrumentation compile, exit 0. `PYTHONPATH=. .venv/bin/python -m pytest tests/test_skill_input_preview.py tests/test_phone_skills_qualification.py tests/test_skill_proposals.py tests/test_note_skill.py tests/test_skill_chat.py -q`: 60 passed. `scripts/qualify_phone_skills.py --execution-only` with frozen skills-execution APKs, fixed aapt and recovery/backend_57/device_logs: exit 0, report docs/verification/backend_57/device_execution.json. Temporary apps/logs removed; approved installed APK unchanged.

Source implementation is awaiting unlocked foreground UI acceptance and later combined daily promotion; do not label those passed. Phase 55 real voice acceptance remains pending. Proceed independently to Phase 58 supported template creation so the owner need not use API/terminal commands. No arbitrary skill/code installation or final visual redesign.
