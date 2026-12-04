# Phase 54 — Explicit background voice lifecycle

Status: implemented awaiting verification (guarded daily deployment and owner screen-off acceptance pending). Baseline: `984f1673788b56767b0f63bc7f2110df4c4b5a3e`.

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
