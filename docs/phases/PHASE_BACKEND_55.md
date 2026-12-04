# Phase 55 — Owner-selected background duration and private battery evidence

Status: implemented awaiting guarded deployment and owner acceptance. Baseline `afb3d3d06833f47e3164decbdf18ebf2079d7a42`. Installed accepted APK: `8cf50c4785760373c8860ab3961d53b88bdf2e6713010be7f9a0b91bfa555c01`.

Add explicit 15/60-minute choices without persistent enablement or automatic restart. Bind the chosen duration to the existing in-memory owner admission; never trust a duration from an intent. Preserve the default 15-minute call, all session/account/permission/audio/Stop checks, accepted voice/models/natives and paused reminder preferences. Add a bounded, private last-session cache report containing only numeric counts, monotonic duration, stop reason and supported battery samples. No audio, transcripts, credentials or profile identifiers. Battery readings describe the whole device; reject drain calculations when plugged in or readings are unknown, and do not extrapolate all-day endurance from a short test.

Backups: `/mnt/data/Companion/recovery/backend_55/before/`. Use cached Android dependencies and strict unchanged-native/model preflight. Check root free space before any new private archive. Ask owner for foreground availability only after the reviewed APK is ready, explaining that Sora must remain closed when Home appears during copying. Actual prolonged screen-off acceptance is distinct from unit tests and a brief 60-minute-mode check.

Battery API reference: https://developer.android.com/reference/android/os/BatteryManager.

The cache file describes the last controlled stop only; an OS process kill can leave the prior completed report. Qualify a new run by capturing the prior report/hash first and requiring a fresh completed report afterward. Determine active service state independently; cache metadata never enables or resumes listening.

## 2026-12-04 — Phase 55 automated and isolated-device checks passed

Standard build/Android test APK/JVM tasks exited 0: 35 JVM tests, zero failures/errors/skips. Existing updater suite: 20 passed. Actual Motorola fresh-package guard class: 3 passed, including synthetic report serialization with null/unknown battery fields, forged unissued duration rejection and exclusive runtime cleanup. No microphone grant, native voice/model startup, personal audio or daily-app mutation. Disposable packages removed. Source/standard artifact hashes recorded under docs/verification/backend_55. Daily candidate is building; strict preservation review, guarded deployment and owner extended-mode acceptance remain pending. A controlled-stop report is not current listening-state authority and may remain from an older run after an abrupt OS kill.

## 2026-12-04 — Phase 55 reviewed candidate ready

Candidate 0fa758cfd27efc8451949f74aee6aa4c0c00e59011be83930a82cd9803d8f855 passed the existing default identity/signer/version/native/model preflight without exceptions: all 32 approved native libraries, 20 old/custom wake assets and approved voice manifest byte-identical to installed 8cf50c47. Source secret scanner exited 0. Root-space precheck satisfies the existing 512 MiB safety margin; the updater must recheck after quiescence. Owner confirmed foreground availability and was told to leave the phone untouched, including when Home appears during copying. No Phase 55 install or microphone start has happened yet. Runtime/source/model preservation and long-duration qualification remain distinct.
