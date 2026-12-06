# Current standalone-phone handoff

Read CLAUDE.md, docs/STATUS.md, docs/DECISIONS.md and the latest phase document first. The user authorizes direct sequential implementation and publishing only to https://github.com/Emii31/Sora.git. Upstream push is disabled. Keep phase completion records and append-only history. Final visual design is deferred; the laptop is a development tool, not a runtime dependency.

## Recent delivered and qualified capabilities

- Phase 55 installed the measured faster recognition worker with the same approved emotional female speaking voice. Phase 60 owner accepted actual skill-list and ordinary conversation replies as clear and prompt. This does not establish universal recognition, quantified latency or all-day endurance.
- Phases 56–59 provide native supported-checklist creation/review, sample and exact-input previews, explicit approval/select/disable, confirmed execution and saved UUID/receipt recovery. Atomic retry recovery protects edited/deleted notes. Actual synthetic process-restart and combined foreground UI tests passed. These controls shipped in Phase 60 daily APK 72a2a4e0.
- Spoken “Show my skills” and “Create a text/note checklist skill called …” list or prepare pending metadata only. They do not approve/run/install code. General autonomous code improvement remains unimplemented.
- Phase 61 adds spoken upcoming-reminder list, read-by-title and exact unique-title cancellation. All-history duplicate/punctuation ambiguity is refused. Cancellation is transactional, retries are idempotent and delivered/lease/revision protections stay intact. Source/Python and synthetic embedded-device qualification passed; final deployment evidence is recorded in docs/verification/backend_61 and STATUS.md.

## Verification and artifacts

Canonical evidence: docs/verification/backend_59, backend_60 and backend_61. Phase records: docs/phases/PHASE_BACKEND_59.md, PHASE_BACKEND_60.md and PHASE_BACKEND_61.md. Source baseline for Phase 61: b3f4819b73ec7848a48b31746b90ad334c3287cf.

Private APKs/build logs/recoverable pre-edit copies: /mnt/data/Companion/recovery/backend_59, backend_60 and backend_61. Private verified backup archives are outside Git in the existing owner-only visualization backup directory. Never publish them, owner recordings, memories, tokens or raw account data. No further old-backup deletion is authorized.

Approved daily app identity is com.miru.companion.phoneprobe. Preserve all 32 native libraries and the voice/ASR/wake manifests/assets exactly using scripts/promote_phone_debug_update.py. Current approved recognition JNI source cache is /mnt/data/Companion/recovery/backend_55_repair/candidate-jni. Do not substitute older baseline JNI libraries. Never install a standard-package synthetic test APK as the daily app.

## Next boundaries

Keep voice synthesis tuning closed unless the owner reports an actual regression. No microphone, camera or background listening activation without owner action. Preserve the owner’s reminder enable/paused state. Qualify new phone functionality on isolated synthetic data before guarded deployment with fresh verified backup. Respect keyguard and other foreground apps.

After Phase 61 deployment, real voice acceptance of its new reminder commands is still a separate check. Remaining project requirements include on-request camera/vision, broader reviewed device tasks/skills, all-day wake/endurance and final visual/avatar/interface design. Singing is not implemented. Desktop/sync stay deferred. Do not mark these complete merely because component or synthetic tests passed.

## Latest verified installed checkpoint

Phase 61 final daily APK: ce992ab209a5bcb4e89e0ab05ae24730bbf8535fc9ed612376ab188820db4fcb. Artifact: /mnt/data/Companion/recovery/backend_61/artifacts/daily-reminder-punctuation-candidate.apk. Canonical final evidence: docs/verification/backend_61/punctuation_repair/. All 32 native/model/wake assets preserved, 105 selected Python tests and physical synthetic task qualification passed; fresh verified backup and separate post-install audit passed. Live reminder roundtrip is pending the owner response, while earlier two live conversation turns were accepted. No new private audio recording was requested or retained. Read STATUS.md for any subsequent result.


## New owner priority: Phase 62 real coding engine

Owner said to prioritize genuine coding and self-improvement rather than small fixes or checklist configuration. Phase 62 source includes code_engine.py, code_engine_api.py, coding_jobs.py, spoken_code.py, tools/learn_code.py and the Android PhoneCodeSandbox/PhoneCodingModel hosts. It writes executable task functions, tests/repairs candidates, preserves regression cases and working versions, provides source diffs and previous-active rollback, and exposes natural background learning/progress/use/improve/rollback. Activation after tests is admitted by the owner's learning request; there is no per-fix approval ritual.

Status: implemented awaiting actual Motorola qualification, not deployed. 94 selected host tests passed; Android compilation passed. The phone disconnected before the qualifier could install any disposable app. No model was transferred and no daily app or audio state was changed by Phase 62. Do not claim real model generation or sandbox execution on the phone yet. Resume with the exact qualification command in docs/phases/PHASE_BACKEND_62.md after ADB reconnects. Use the newest frozen ready APKs, never an earlier engine-only snapshot. Keep voice assets frozen and promote only after actual qualification and strict guarded backup/update validation. Full native/core self-rewriting and imported-skill acquisition remain future work; current modules are bounded JSON programs.
