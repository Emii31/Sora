# Backend phase 30 — Android-local reminder notification consumer

Date: 2026-11-30. Starting checkpoint after publishing pending history: 1b5d587786b2c4bb84d57be5f643b54bc49ba0a4.

## Completion — verified on Motorola, 2026-11-30

The dependency blocker is resolved. Full app Java compilation and all 12 Android unit tests passed. The complete Python 3.12 APK and matching instrumentation APK built successfully with the existing isolated interpreter. No dependency versions, voice models or production runtime APIs changed.

Two actual-device instrumentation cases passed in newly installed disposable standard-package app/test APKs: denied notification permission kept due work scheduled; granting permission allowed the existing background service to post the expected notification and acknowledge it; a cancelled reminder was not posted; the receipt survived an actual app-process restart; the dismissed delivered reminder did not return and its backend revision stayed unchanged.

The harness removed both temporary packages and verified the approved phoneprobe voice APK fingerprint was unchanged. It did not access that app's private data and created no ADB forward/reverse transport. This qualifies the reminder implementation, not a replacement daily-use voice APK. Final combined-app packaging/design and force-stop/reboot wake behavior remain deferred.

The first device attempt found an instrumentation DEX package-access error before reminder delivery. Corrected only test-side access using reflection; no production visibility/API changes. The corrected test APK passed both device cases. Canonical evidence: docs/verification/backend_30/motorola_reminders.json and COMPLETION_EVIDENCE.md.

## Implementation

- Added a small Java delivery policy and a native client for the existing user-enabled MiruConnectionService. No new service, boot receiver, app screen, design, voice model or speech setting.
- The consumer polls every 15 seconds only for an active embedded-phone HTTP loopback account. It rejects remote hosts, userinfo, paths/queries and redirects; bearer and lease credentials are never logged or written to the receipt ledger. Remote sessions retain their existing SSE behavior.
- Checks notification/channel permission before claim and before posting. The existing connection-enable action can request Android notification permission independently of screen capture. Denial leaves backend work pending.
- Uses stable account/delivery notification tags, private lock-screen visibility and only-alert-once updates. Persists account-scoped delivery receipts synchronously before backend acknowledgement. A retry with a saved receipt acknowledges without posting again. Cancelled linked-task acknowledgement removes the corresponding notification.
- Closes in-flight work on service shutdown/logout, guards account changes, clears old-account visible reminder notifications on explicit disconnect and retains receipts across service/process restarts. No automatic permission bypass or exact-alarm claim.

## Initial implementation verification (historical)

Selected isolated pytest: 67 passed, including execution of the actual Java JUnit suite. Direct JUnit: 8/8 passed (ordering, denied permissions, session changes, post/storage failure, lost ack/restart and loopback-origin restrictions). The notification adapter, delivery class and existing profile store compiled against the actual Android 35 SDK with JDK 21; only non-fatal deprecated compatibility API warnings.

The first offline Gradle task inspection lacked cached plugins. A normal resolution attempt then found missing generated Cordova variables. Restored exact lockfile dependencies with npm ci --ignore-scripts --no-audit --no-fund and regenerated platform inputs with npx --no-install cap sync android. Tracked generated inputs stayed unchanged; no dependency version edits. Subsequent offline task inspection passed. App Java compilation/unit-test result is recorded separately in the evidence; Python/voice packaging tasks are deliberately excluded from that check.

## Boundaries

No replacement APK was installed and the approved phone voice prototype remains untouched. Actual Android notification display/permission/Doze behavior on the Motorola remains unverified. Native delivery code is implemented; physical integration verification is pending.

This is a foreground-service consumer, not a force-stop/reboot wake guarantee. While Android allows the existing service and backend to run, polling is every 15 seconds plus scheduling/network delay. Process death preserves backend schedules and receipt data; missed reminders recover after service/backend restart. No AlarmManager/WorkManager scheduling, wake lock or hidden daemon was added.

Delivery remains at least once. A crash after Android accepts notify but before receipt persistence can repeat an attempt; stable tags/only-alert-once reduce duplicate alerts while an existing notification is active. Persisted receipts prevent ordinary lost-ack repeats, including after dismissal/restart. The backend lease is 60 seconds. Notifications are posted through Android; posting does not prove that the owner read them.

Next action stays within Phase 30 until native functionality is qualified; do not retune voice or begin final app design.

## Publication recovery

Fetched origin/main after the first authenticated push was rejected as non-fast-forward. The remote-only change was the owner's earlier README deletion (1161191). Merged it without conflicts or history rewriting as 1b5d587, then pushed all 50 previously pending local commits plus that merge. Verified local and live remote HEAD both 1b5d587786b2c4bb84d57be5f643b54bc49ba0a4. Upstream remained untouched. Authentication was held only in the temporary publication process, not Git config or repository files.

### Phase 30 final verification boundary

Native consumer implementation is complete; full integration status is **implemented awaiting verification**. The bounded app Java build exited 124; one offline cached retry exited 1 due to uncached existing push-plugin Firebase/Kotlin dependencies. Focused source/API tests (67), Java policy tests (8) and final actual Android SDK adapter compilation passed. No APK installation, physical notification success or force-stop/reboot delivery claim. Canonical outcome: docs/verification/backend_30/android_build_results.txt. Next action remains final build/device verification for this implementation; no Phase 31 started.

### Phase 30 publication checkpoint

Implementation checkpoint e3f4f2bf7b18ef2cc791cf37f3c453b5291dc885 was pushed successfully to origin/main and matched live remote HEAD. Prior pending history is published. Native implementation remains awaiting complete APK/device verification for the documented dependency-resolution reason. The Java test evidence retained an extra blank EOF line at initial checkpoint; normalized that whitespace only, with raw output preserved outside Git, then reran whitespace/history checks. No test results or historical log entries removed.

### Phase 30 completed-verification publication

Checkpoint 13c8eb4b91da37febb7481b234d1e2b5fb7116e8 was committed and pushed successfully to origin/main. Live remote HEAD matched local HEAD. The Motorola qualification, safety harness, test-side classloader fix and sanitized evidence are published. Upstream untouched; no force push or persisted Git credential.
