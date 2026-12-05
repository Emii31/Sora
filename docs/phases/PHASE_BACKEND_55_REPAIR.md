# Phase 55 repair — Quiet input and background first-reply latency

Status: in progress. Baseline `b515d887e6bbd26532e980a71fad24a7bec7377f`. Owner reports slow replies and unanswered questions after successful wake/vibration; do not mark Phase 55 fully accepted.

Existing non-content evidence: 266.217-second unplugged run, 60-minute selection, 12 wakes, 7 replies, 3 HTTP no-speech results. Bridge numeric events confirm all three were rejected by the pre-ASR fixed energy gate. Last seven played records: release-to-speaker median 7.289 s, max 13.367 s; median ASR 2.485 s, chat 2.481 s, speech-first-PCM 1.955 s. These timings start after capture ends, not at the end of the owner's spoken sentence. Java can also discard a post-wake command when its endpoint recognizer never produces words; the two other wakes are not automatically assumed to be valid unanswered questions.

Prepare a bounded input-only level/trim helper and synthetic tests, preserving the original gate for noise/low-confidence waveforms. Reuse existing authenticated, no-history-write voice chat warmup after the background worker restarts. Keep all approved synthesis/native/model bytes unchanged. Validate the same clip locally before promoting any level change.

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
