# Phase 55 — Owner-selected background duration and private battery evidence

Status: deployed awaiting unplugged owner acceptance and fresh completed report. Baseline `afb3d3d06833f47e3164decbdf18ebf2079d7a42`. New installed APK: `0fa758cfd27efc8451949f74aee6aa4c0c00e59011be83930a82cd9803d8f855`; source checkpoint `90dce6b` published to origin/main.

Add explicit 15/60-minute choices without persistent enablement or automatic restart. Bind the chosen duration to the existing in-memory owner admission; never trust a duration from an intent. Preserve the default 15-minute call, all session/account/permission/audio/Stop checks, accepted voice/models/natives and paused reminder preferences. Add a bounded, private last-session cache report containing only numeric counts, monotonic duration, stop reason and supported battery samples. No audio, transcripts, credentials or profile identifiers. Battery readings describe the whole device; reject drain calculations when plugged in or readings are unknown, and do not extrapolate all-day endurance from a short test.

Backups: `/mnt/data/Companion/recovery/backend_55/before/`. Use cached Android dependencies and strict unchanged-native/model preflight. Check root free space before any new private archive. Ask owner for foreground availability only after the reviewed APK is ready, explaining that Sora must remain closed when Home appears during copying. Actual prolonged screen-off acceptance is distinct from unit tests and a brief 60-minute-mode check.

Battery API reference: https://developer.android.com/reference/android/os/BatteryManager.

The cache file describes the last controlled stop only; an OS process kill can leave the prior completed report. Qualify a new run by capturing the prior report/hash first and requiring a fresh completed report afterward. Determine active service state independently; cache metadata never enables or resumes listening.

## 2026-12-04 — Phase 55 automated and isolated-device checks passed

Standard build/Android test APK/JVM tasks exited 0: 35 JVM tests, zero failures/errors/skips. Existing updater suite: 20 passed. Actual Motorola fresh-package guard class: 3 passed, including synthetic report serialization with null/unknown battery fields, forged unissued duration rejection and exclusive runtime cleanup. No microphone grant, native voice/model startup, personal audio or daily-app mutation. Disposable packages removed. Source/standard artifact hashes recorded under docs/verification/backend_55. Daily candidate is building; strict preservation review, guarded deployment and owner extended-mode acceptance remain pending. A controlled-stop report is not current listening-state authority and may remain from an older run after an abrupt OS kill.

## 2026-12-04 — Phase 55 reviewed candidate ready

Candidate 0fa758cfd27efc8451949f74aee6aa4c0c00e59011be83930a82cd9803d8f855 passed the existing default identity/signer/version/native/model preflight without exceptions: all 32 approved native libraries, 20 old/custom wake assets and approved voice manifest byte-identical to installed 8cf50c47. Source secret scanner exited 0. Root-space precheck satisfies the existing 512 MiB safety margin; the updater must recheck after quiescence. Owner confirmed foreground availability and was told to leave the phone untouched, including when Home appears during copying. No Phase 55 install or microphone start has happened yet. Runtime/source/model preservation and long-duration qualification remain distinct.

## 2026-12-04 — Phase 55 guarded deployment started

Owner confirmed the phone is ready and will remain untouched, including the temporary Home screen. Begin strict default backup/update of candidate 0fa758cf over accepted 8cf50c47. No preservation exceptions, microphone grants/activation or reminder enablement. Require verified private archive, unchanged immediate bytes and account/history/core snapshots before normal warmup. Durable log: /mnt/data/Companion/recovery/backend_55/promotion.log. Installation is not yet claimed; inspect this log and installed hash before any retry after interruption.

## 2026-12-05 — Phase 55 guarded update verified; unplugged owner check pending

Strict updater completed with Sora left closed during copying: verified private backup, same-identity installation, unchanged immediate private bytes and account/history/core snapshots, then normal local voice warmup. Independently verified installed APK 0fa758cfd27efc8451949f74aee6aa4c0c00e59011be83930a82cd9803d8f855, preserved reminder preferences and active profile, and inactive background service before owner testing. No assistant microphone grant/start or reminder enablement. Source checkpoint 90dce6b208ee34a2071c6fe2965011f0e5658045 matches origin/main. All 32 native libraries and voice/wake assets unchanged.

The prior completed report is absent. The first metadata check incorrectly trusted adb exec-out's return code for a missing cat target; corrected it with a remote shell test -f before parsing, without touching app data. Owner was asked to unplug first, explicitly choose 60 minutes, run a few locked-screen conversations over about three minutes, Stop while still unplugged and reconnect. This tests new selection/turn/Stop/report behavior, not completion of a full hour or all-day battery. Evidence: promotion.json and post_update_defaults.json. Host free space is now about 0.64 GiB with ten verified backups retained; resolve future backup capacity before another large archive, and do not delete verified backups without authorization.


## Owner feedback and repair status — 2026-12-05

Owner reported slow replies and unanswered post-wake questions. Phase 55 is not accepted as daily-conversation ready. Follow PHASE_BACKEND_55_REPAIR.md for measured gate/latency diagnosis, consented clip cleanup, one-time backup retention, and pending guarded repair installation/live acceptance.
