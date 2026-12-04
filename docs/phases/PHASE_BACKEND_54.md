# Phase 54 — Explicit background voice lifecycle

Status: verified for explicit bounded screen-off wake/reply/notification Stop; all-day endurance remains unqualified. Baseline: `984f1673788b56767b0f63bc7f2110df4c4b5a3e`. Source/deployment checkpoints `78a95e2` / `814a678` published and origin/main verified.

Implement an owner-started, 15-minute background/screen-off microphone test mode in the optional debug voice bundle. Preserve the accepted Sopro/Small/Qwen voice assets, custom wake threshold, full owner session, task-review boundaries and paused reminder preferences. No boot/restart activation or microphone grants through ADB. Final visual design remains deferred.

Start requires the visible owner screen, microphone and notification permission, an active local session and a one-use expiring in-memory ticket. The foreground service must expose Stop, stop on expiry/account/audio/permission failure, and keep fixed-port voice-worker ownership exclusive. Prepare and test independent APKs before any guarded daily update. Real screen-off acceptance and battery qualification must be recorded separately from automated tests.

Pre-edit backups: `/mnt/data/Companion/recovery/backend_54/before/`.

Android requirements: https://developer.android.com/develop/background-work/services/fgs/service-types#microphone and https://developer.android.com/develop/background-work/services/fgs/restrictions-bg-start.

## Automated and isolated-device verification

The final standard Gradle `:app:assembleDebug :app:assembleDebugAndroidTest :app:testDebugUnitTest` build exited 0. 31 JVM tests passed (including concurrent runtime ownership and expiring/revocable admission). The existing updater regression suite passed 20/20. On the Motorola, fresh disposable packages passed both `BackgroundVoiceGuardInstrumentedTest` cases without microphone permission or loading voice models, then were removed. A first package-absence query used an overly strict subprocess check; Android returns 1 for absent packages, so no installation occurred on that attempt. Explicit device-state/empty-result checks fixed the test orchestration without weakening the absence guard.

Evidence: `docs/verification/backend_54/{jvm_results.json,updater_tests.txt,device_guard_results.txt}`. External standard build logs and frozen APKs are under `/mnt/data/Companion/recovery/backend_54/`.

## Qualified daily candidate

Qualified build exited 0. Candidate `/mnt/data/Companion/recovery/backend_54/artifacts/daily-background.apk`, SHA-256 `8cf50c4785760373c8860ab3961d53b88bdf2e6713010be7f9a0b91bfa555c01`, passed the updater's default identity/signer/version checks without any replacement/addition allowance. All 32 native libraries, 20 old/custom wake assets and approved voice-model manifest are byte-identical to installed baseline 443f2556. Source secret scanner exited 0. Qualified standard build and 2/2 no-microphone phone guards were rerun after the call-interruption guard; final artifact/source hashes are recorded.

The approved voice screen is not foreground, so no guarded daily installation was attempted. Ask owner to open Sora Voice Test and leave the phone available for verified private backup/in-place update. Keep background microphone off until the owner explicitly starts it afterward. Real screen-off wake/reply/Stop and all-day battery remain pending. No daily app/data change or microphone activation has occurred in Phase 54.

## 2026-12-04 — Phase 54 guarded deployment started

Owner confirmed foreground availability. Qualified candidate 8cf50c47 is ready for the existing strict updater without any native/model replacement allowance. Begin private verified backup, quiescence, in-place installation and unchanged account/history/core verification. Keep background listening off; no microphone grant or paused-reminder enablement. Durable updater log: /mnt/data/Companion/recovery/backend_54/promotion.log. Installation is not yet claimed. If interrupted, inspect this log and installed hash before retrying; never launch a second updater during backup/install.

## 2026-12-04 — Backup refusal diagnosed before installation

First transfer was refused because the fresh device tar checksum did not match the host archive; installed APK was independently confirmed unchanged at 443f2556. Two short quiescent device checks matched, while a longer streamed comparison showed source hashes changing during transfer. Owner confirmed reopening Sora after Home appeared. Clarified that the app must remain closed while copying. No verification was weakened, no backup deleted and no update installed. Keep the unverified archive separately; do not present it as a verified restore point. Proceed with one guarded retry while the owner leaves the phone untouched. Existing disk-space guard remains enforced. Evidence: backup_refusal_diagnosis.json, repeated_device_tar_diagnosis.json, transport_diagnosis.json.

## 2026-12-04 — Phase 54 guarded deployment verified, owner screen-off test pending

With Sora left closed during copying, the unchanged strict updater completed: verified owner-only private backup, lifecycle/UID quiescence, in-place install, byte-identical private data immediately afterward, matching account/history/core snapshots and normal local voice warmup. All 32 approved natives, old/custom wake assets and voice-model manifest preserved. Installed candidate SHA-256 8cf50c4785760373c8860ab3961d53b88bdf2e6713010be7f9a0b91bfa555c01 independently verified. Reminder preferences exactly match the verified archive and active profile is preserved; background voice service is not running. No assistant microphone grant/start, uninstall or data clear. Source checkpoint 78a95e2 is verified on origin/main; upstream untouched.

Evidence: promotion.json, post_update_defaults.json and publish_checkpoint.json under docs/verification/backend_54. Owner was asked to explicitly Start the 15-minute mode, wait for actual listening, lock screen, wake/question/reply, then use notification Stop. Result pending; do not infer real screen-off acceptance or all-day battery from synthetic guards. Host free space is about 0.6 GB after preserving both the unverified failed archive and fresh verified backup; no archives deleted. Avoid another large build/backup until space is addressed.

## 2026-12-04 — Phase 54 owner screen-off acceptance passed

Owner explicitly started the 15-minute background mode, locked the Motorola, woke Sora, heard the approved voice reply and used notification Stop; confirmed all three worked. Independent follow-up found no running BackgroundVoiceService. No diagnostic recording or raw transcripts collected. Optional whitelisted lifecycle logs yielded no retained events, so no event counts are inferred. Acceptance evidence: docs/verification/backend_54/owner_live_acceptance.json.

Phase 54 is verified for this bounded owner-controlled screen-off conversation/Stop flow. Retain the 15-minute limit and no-auto-restart policy; all-day battery, prolonged/OEM interruption recovery and singing remain unqualified. Source/deployment checkpoints are on origin/main; final acceptance records are ready for checkpoint. Host has about 0.6 GB free; identify the first failed/unverified archive for optional owner-approved cleanup while retaining every verified backup before another large build.

## 2026-12-04 — Owner-approved failed-copy cleanup

Owner approved deleting only the first failed/unverified Phase 54 archive. Rehashed the fresh verified archive against its successful receipt before deletion, then removed only the exact failed archive with SHA-256 8586f66c67cf6c5f200e8c1c37d2faf06dc44c5927d713c4d982dd57a51682df (1,935,554,048 bytes). Failed-attempt metadata and all nine verified archives remain; verified inventory unchanged. Btrfs free-space accounting settled afterward to about 2.4 GB free. Evidence: failed_archive_cleanup.json. No app/data/model or permission changes. Phase 54 remains verified; next core work is longer owner-controlled background use and interruption/battery qualification, retaining the accepted voice and monitoring backup capacity.
