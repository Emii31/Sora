# Phase 55 repair — Quiet input and background first-reply latency

Status: implemented awaiting owner live verification. Installed repair: `0f16f3c5`. Baseline `b515d887e6bbd26532e980a71fad24a7bec7377f`. Owner reports slow replies and unanswered questions after successful wake/vibration; do not mark Phase 55 fully accepted.

Existing non-content evidence: 266.217-second unplugged run, 60-minute selection, 12 wakes, 7 replies, 3 HTTP no-speech results. Bridge numeric events confirm all three were rejected by the pre-ASR fixed energy gate. Last seven played records: release-to-speaker median 7.289 s, max 13.367 s; median ASR 2.485 s, chat 2.481 s, speech-first-PCM 1.955 s. These timings start after capture ends, not at the end of the owner's spoken sentence. Java can also discard a post-wake command when its endpoint recognizer never produces words; the two other wakes are not automatically assumed to be valid unanswered questions.

Prepare a bounded input-only level/trim helper and synthetic tests, preserving the original gate for noise/low-confidence waveforms. Reuse existing authenticated, no-history-write voice chat warmup after the background worker restarts. The initial capture repair keeps all approved bytes unchanged. The separately qualified follow-up replaces only the exact reviewed ASR worker, freezing all synthesis/model/wake bytes and the other 31 natives. Validate the same clip locally before promoting any level change.

Owner explicitly consented to one private diagnostic question in a separate offline app, local comparison, no uploads, then deletion. Diagnostic app must be fresh, lack Internet permission, record only after the owner's explicit button press, and never touch the daily app's data or execute a conversational task. The one approved recording was subsequently collected, compared locally and deleted; see the dated evidence below. No further recording is authorized or retained.

Source backups: `/mnt/data/Companion/recovery/backend_55_repair/before/`. Recording consent did not authorize archive deletion. The later separate one-time backup retention approval was applied exactly as documented below.

## 2026-12-05 — Phase 55 owner rejection and matched private diagnosis

Owner reports slow replies and missed questions despite wake vibration. Do not mark Phase 55 accepted. Existing counters: 60-minute selection, 266.217-second unplugged run, 12 wakes, seven replies, three no-speech responses. Numeric bridge outcomes prove all three were fixed energy-gate rejections before ASR. Last seven played records median release-to-speaker 7.289 s (max 13.367), ASR 2.485 s, chat 2.481 s, first PCM 1.955 s. Two other wakes are not automatically assumed to be valid unanswered questions.

Owner explicitly allowed one offline private diagnostic clip. Fresh marker-guarded Sora Speech Check lacked Internet permission and required owner Record/Android microphone access; daily app stayed unchanged. Same approved Small weights and 28 native library bytes were verified. Initial preparation preserved words but did not reproduce quiet rejection or speed ASR. A bounded recognition-context experiment using the same Whisper library/model preserved the requested words and reduced matched ASR median from 2.470 s to 1.761 s. Five public generated sentences showed no additional word errors (one existing error in each setting); short-window performance is promising, not a broad accuracy guarantee or end-to-end improvement claim. All raw/private clip files and ASR log deleted; both disposable packages uninstalled. No raw audio was copied to host or uploaded; only numeric/boolean evidence retained.

42 JVM tests passed including gain/trim/noise guards and authenticated prewarm cancellation. Background chat prewarm source fix is prepared but not deployed. No repair is installed: daily APK remains 0fa758cf. A concrete backup cleanup proposal retains three newest verified snapshots and would remove seven older payloads only after explicit approval; current root space cannot hold another verified archive. Keep all archives until approval. Repair source/artifacts: recovery/backend_55_repair; records: docs/phases/PHASE_BACKEND_55_REPAIR.md and docs/verification/backend_55_repair/.


## 2026-12-05 — Explicit one-time backup retention cleanup

Owner approved keeping the newest three verified snapshots and deleting only the seven older archive payloads listed in BACKUP_RETENTION_PLAN.md. All ten planned archives were rehashed before action. Removed exactly 12,672,667,648 bytes; the retained three archive payloads and all ten backup receipts/metadata remain. Two unrelated incomplete-attempt archives were outside this approval and remain untouched. No phone data changed and no automatic future cleanup was authorized. Receipt: docs/verification/backend_55_repair/backup_cleanup_receipt.json. Independent inventory confirms the exact seven absent and exact three present; disk space is sufficient to prepare the next guarded backup.


## 2026-12-05 — Phase 55 capture/prewarm repair qualification

Implemented bounded input-only gain/trim after wake, sustained-activity fallback when the lightweight endpoint decoder has no words, exact 10-second PCM cap, and explicit no-speech retry feedback. Main Whisper remains authoritative for words; noise guards remain. Added authenticated cancellable background chat prewarm before listening, and version-2 numeric reports separating capture-side rejection from bridge HTTP 422. The smaller recognition-context experiment is diagnostic only and is not in this daily candidate; all existing ASR/synthesis/model bytes remain protected.

Offline Gradle `:app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` with background/Vosk/custom wake properties: exit 0, 45 JVM tests, no failures/skips. `.venv/bin/python -m pytest tests/test_phone_update_preflight.py -q`: exit 0, 20 passed. Fresh marker-guarded Motorola instrumentation `BackgroundVoiceGuardInstrumentedTest` with `sora_disposable_background_voice=1`: 3 passed; microphone never granted/started; both disposable packages removed. Two harness setup attempts stopped before instrumentation (absent-package return code and missing fresh files directory), with no daily-app changes.

Built daily-capture-repair.apk with existing approved JNI. Strict updater `validate` passed unchanged signing/version, all 32 existing native libraries, voice manifest and wake assets. Candidate SHA256 `6c3462d4b94bd649faf80fca6cc15ffd7ac817eb361ae9d6e46ec15653f047bc`. Evidence: capture_jvm_results.json, capture_guard_results.txt, candidate_review.json under docs/verification/backend_55_repair. Live owner conversation reliability and end-to-end latency remain pending. Owner confirmed phone ready; guarded fresh-backup installation started, outcome must be checked in promotion.json before any success claim.


## 2026-12-06 — Guarded repair installed; owner asleep, live acceptance pending

First updater attempt refused before backup/install because the old runtime did not become ready. Confirmed the approved UID had only its Java process, performed one normal lifecycle quiesce/force-stop, then reran the unchanged updater. Retry verified a fresh complete private backup, installed in place, verified private bytes immediately after installation and preserved conversation/core snapshots, and restored normal voice readiness. Promotion receipt: docs/verification/backend_55_repair/promotion.json. No rollback, uninstall, data clear or weaker preservation rule.

Independent post-install check: SHA256 6c3462d4b94bd649faf80fca6cc15ffd7ac817eb361ae9d6e46ec15653f047bc; profile/auth fields preserved; reminder preference bytes identical and paused; background voice off. All 32 approved native libraries, ASR/speaking models and wake assets remain unchanged. Owner is sleeping and explicitly authorized continued work. Do not start microphone, retain another private clip or play test replies while they sleep. Live missed-question acceptance and end-to-end timing are pending, not inferred from JVM/guard tests or ASR microbenchmarks.

The original three retained verified restore points remain, plus the newly verified pre-repair backup. No further old-archive deletion was performed or authorized. Independent numeric evidence: independent_post_install.json; prior report hash and trace row count recorded for fresh owner testing later.


## 2026-12-06 — Generated-only recognition-window qualification in progress

Installed capture/prewarm repair checkpoint 0e29859a73387a3d96a40fa8ee12c0506bd9b511 was pushed and live origin/main matched. Owner is asleep and authorizes continued unattended work. Broaden the diagnostic-only smaller recognition window check to 28 generated English fixtures: ordinary questions, note/reminder commands, very short stop/cancel/no, explicit negations, longer sentences, two synthetic voices and four low-amplitude variants. Use an isolated fresh offline package with microphone permission absent, no speaker/chat/tasks, same approved recognition weights/library, alternating 512/256 order and numeric-only report. Generator: scripts/generate_public_asr_fixtures.py. Daily speaking voice/model/native bytes remain unchanged. Do not infer human-accent acceptance or promote a shorter window merely because synthetic medians improve; check per-case word errors/critical commands first.


## 2026-12-06 — Broader generated ASR result and separate candidate preparation

Generated-only Motorola run completed: 28 cases/56 measured calls, warmups excluded, alternating order. Median 512-floor ASR 2.711 s vs 256-floor 1.518 s (recognition only). Both settings have eight word errors over six cases, 22 exact cases; no per-case error regression. All nine selected stop/cancel/negation cases are exact. All four quiet prepared fixtures pass the unchanged energy gate, three using bounded gain. This is not error-free recognition, human-accent acceptance or end-to-end conversation timing. Seven backend completed-turn/warmup tests also passed.

First generated-only harness attempt refused a fixture checksum before model comparison; disposable packages were removed and daily APK stayed unchanged. Retry used individually checksum-verified ADB push/private copies of public synthetic fixtures and public weights, then removed the unique public staging directory and both disposable apps. No personal clip, microphone, speaker, task/chat operation or upload. Numeric reports: public_window_comparison.json, public_window_summary.json, public_window_cleanup.json; instrumentation: public_window_instrumentation.txt.

Prepare canonical bridge-compatible ASR source/build instructions and a separate 256-floor candidate, using existing Whisper 1.8.5 static libraries and unchanged Small model. Default source build remains 512; 256 requires explicit build argument. Qualification must also exercise the exact production-protocol worker before considering any updater allowance. The installed daily APK remains 6c3462d4; its native guard has not been relaxed and no faster recognition worker is installed.


## 2026-12-06 — Exact faster recognition worker qualified for guarded promotion

Exact production-protocol worker completed 28 generated fixtures with 22 exact cases and eight total word errors, identical per-case error counts to the diagnostic setting. Median ASR 1.485 s; this is not live send-to-speaker timing. Canonical source/build script reproduces the NDK-stripped packaged binary byte-for-byte. Unstripped-vs-packaged hash refusal was resolved by proving the standard NDK symbol-stripped binary exactly matches the APK; no hash guard was bypassed. One successful run's host report filename was wrong, so results were not claimed until a fresh generated-only run completed and was collected. Disposable apps/public staging removed; no recording or playback.

Prepared daily candidate 0f16f3c5aee9861e82b9f560a97d0572debc6a2a25b446a7bc20e3a9e8f5cd89 against installed 6c3462d4. Exact APK/native review changes only libvoice_asr.so; 31 other existing native libraries, every model-manifest byte and wake asset remain identical. Source default remains 512; explicit qualified build selects 256.

Added an explicit ASR-worker-only updater allowance bound to old/new APK hashes, old/new worker hashes and unchanged model manifest. Default guard still refuses replacement. No extra/removed/other changed natives, model changes, wake changes, signer/package mismatch or combined exception is accepted. Updated receipts report one changed worker and 31 unchanged libraries rather than claiming all natives identical. All 34 updater tests passed, preserving the original 20 tests; seven backend warmup/completed-turn tests also pass. Model/synthesis bytes are not changed.

Owner authorizes continued repair while asleep. Proceed only through a new verified private backup and guarded in-place installation; keep microphone/listening off, reminders paused, do not play audio. Live owner acceptance stays pending.


## 2026-12-06 — Faster recognition repair installed and independently preserved

Guarded promotion completed with a new verified full private backup and in-place install. Installed APK SHA256 `0f16f3c5aee9861e82b9f560a97d0572debc6a2a25b446a7bc20e3a9e8f5cd89`; previous capture/prewarm repair `6c3462d4b94bd649faf80fca6cc15ffd7ac817eb361ae9d6e46ec15653f047bc`. Exactly one reviewed ASR native worker changed, SHA256 `2a507ff2573cea4a81380bc8595fa458744a7a16d295e8dcd9ae63283d0e6560`; 31 other existing natives, full model manifest and wake assets identical. Source rebuild reproduces that binary. All 34 updater tests and seven backend warmup tests passed; capture qualification remains 45 JVM/three phone guard tests passed.

Promotion verified private bytes unchanged immediately after install and conversation/core snapshots preserved. Independent check verified installed hash, unchanged profile/auth fields and reminder bytes, reminders paused, background voice off and RECORD_AUDIO app-op not running. Personal trace still has 49 rows and prior session report hash is unchanged: no synthetic turns were added to owner history. Evidence: fast_asr_promotion.json, fast_asr_independent_post_install.json, fast_asr_apk_review.json and asr_worker_allowance.json.

Then closed only the approved foreground app normally and through the existing exact-UID controlled stop; no approved app/native processes remain. Sleep handoff evidence: sleep_handoff_state.json. No microphone, speaker, new private clip, real contact, outgoing message/call or background listening was used/enabled during unattended qualification. Disposable apps and generated public staging were removed. The three original retained verified snapshots and both new verified update backups remain; no further archive deletion.

Status: implemented awaiting owner live verification. Recognition-only matched median improved 2.711 → 1.518 s, exact production-worker median 1.485 s; both settings retain eight fixture word errors/22 exact cases. Do not claim error-free recognition, live conversation latency, full-hour endurance or all-day battery. Next necessary boundary is owner-enabled foreground/background wake-and-question acceptance, fresh v2 report/capture-vs-bridge counters and new turn timings; do not start listening while the owner sleeps. Approved Sopro speaking voice remains unchanged.
