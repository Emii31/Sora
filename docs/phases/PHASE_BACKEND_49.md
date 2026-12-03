# Phase 49 — Owner-controlled standalone phone reminders

2026-12-03. Status: verified. Automated/device qualification, guarded daily deployment, owner activation and screen-closed delivery acceptance passed. Physical reboot/deep-idle remain unverified. Baseline: 135bb28ff23b758ed1ae094e52d3d4050758a342 (published; live save/read accepted). Approved speaking voice and recognition profile are frozen.

Reuse the existing notification consumer and foreground service, adding an explicitly enabled phone-local mode. Provide functional reminder review/pause/cancel and permission controls in the current test screen; final visual design remains deferred. No microphone, screen/camera capture, Wi-Fi peer or laptop dependency for delivery. New mode stays off until owner activation.

Timer polling alone is insufficient when Android suspends an app. Add a title-free next-wake projection over the account's durable schedule/leases, refresh it after committed changes, and use Android exact wake alarms with explicit notification/Alarms & reminders access. Reuse the existing service on wake, bootstrap embedded Python without voice models, and hold only a bounded delivery wake lock. Re-arm saved wake metadata after ordinary reboot/unlock; never bypass Android force-stop or permission denial. Preserve stable delivery IDs and claim/post/ack deduplication, stale cancellation checks and account isolation.

Verify source, permission refusal/account invalidation, actual local notification delivery and process-death recovery in disposable app packages on a separate test port. Do not stop/alter the approved app for qualification. Real owner permission activation comes after a concrete qualified APK/update; no automatic grants on the owner's package. Any global device-mode/reboot test requires separate owner involvement. Do not claim physical reboot/Doze verification from simulated tests.

References: [Android alarm scheduling](https://developer.android.com/develop/background-work/services/alarms) and [foreground-service background-start exemptions](https://developer.android.com/develop/background-work/services/fgs/restrictions-bg-start). Exact user-requested alarms can wake outside app lifetime and permit foreground work; Android permission, battery/idle quotas and first-unlock/force-stop behavior remain platform constraints.

## Implementation and qualification in progress

Added `/api/reminders/next-wake` (authenticated, no-store, time only; includes lease expiry), native refresh after committed create/edit/cancel, a private immutable exact-alarm receiver and bounded 60-second delivery wake lock. `MiruConnectionService` gains an explicit local-only mode without SSE, capture, phone-action polling, microphone or voice-model startup. Full current session validation and credential-change invalidation apply. Existing notification receipt/claim/ack handling is retained. New controls list/paginate and revision-cancel saved reminders, pause delivery, and request Android permissions only on owner action. Notification taps lead to reminder review.

Production embedded port remains 5001. A bounded build-time test port isolates disposable test apps on 15049. No peer connection, global battery-mode change, real contact or owner notification access is needed. Qualification targets only the exact synthetic notification key, not a full notification dump.

Backend/spoken-task tests: `PYTHONPATH=. .venv/bin/python -m pytest tests/test_reminders.py tests/test_reminders_api.py tests/test_spoken_tasks.py tests/test_voice_task_commands.py -q` → 70 passed. Update preflight: `PYTHONPATH=. .venv/bin/python -m pytest tests/test_phone_update_preflight.py -q` → 10 passed. Evidence: `docs/verification/backend_49/`. Native build/device/promotion results will be recorded before publication. One test-build import ambiguity was corrected (`java.net.Proxy`); no system packages installed. An initial system-Python test attempt failed for missing pluggy; the correct isolated interpreter passed without package changes.

## Verified qualification

Final focused Python regression: 87 passed, exit 0. Android JVM suite: 26 passed, zero failures/errors/skips. Final isolated build succeeded. Actual Motorola qualification passed: fresh package refused activation without permissions; after test-only grants, a scheduled immutable alarm cold-started a new app process after the host killed its exact verified disposable UID/PID; the exact synthetic notification appeared. Backend state and durable receipt confirmed delivery, cancelled work stayed cancelled, and changing the test credential disarmed delivery. Pause passed. Test apps removed, approved app untouched during qualification. No physical reboot/global Doze/owner permission changes were performed.

The initial instrumentation-finished setup exited its target before the intended kill. Replaced that setup with a standalone debug-only host guarded by standard package, test port, explicit opt-in and private fresh-install marker. Re-ran complete cold recovery successfully; do not interpret the earlier teardown as a product failure or a successful recovery test. Public evidence contains outcomes only; raw synthetic notification/instrumentation logs remain in external recovery.

Daily candidate SHA-256: `64b1c6ba0dbaa7bc3d37dfeea3f910b779c0e018edf73c8895bfb58f63e29135`. Same identity/signer, all 28 native libraries byte-identical, complete model manifest identical, packaged `reminders.py`/`reminders_api.py` match source and normal embedded port is 5001. Candidate is `/mnt/data/Companion/recovery/backend_49/artifacts/daily-reminders-candidate.apk`. No new model/voice settings. Controlled installation is in progress; owner activation and screen-closed acceptance remain pending.

Canonical evidence: `tests_final.txt`, `android_unit_results.json`, `motorola_wake.json`, `candidate_preflight.json`, `secret_scan.json` and, once guarded installation succeeds, `promotion.json`, under `docs/verification/backend_49/`. Exact commands are in `COMMANDS.md` there. Existing history documents remain append-only from baseline 135bb28. Final visual design and all desktop/peer work remain deferred.

## Guarded daily deployment — passed

Owner reconnected after the initial pre-install USB refusal. Guarded retry exited 0, verified the complete permission-protected private backup, installed in place and verified unchanged private data before launch. Account/history/core snapshots matched afterward; all 28 libraries and entire model manifest remain identical, Small ASR was not replaced, native voice bridge ready. No uninstall, clear-data, peer use or owner permission grant. See promotion.json. Installed candidate SHA-256 is 64b1c6ba0dbaa7bc3d37dfeea3f910b779c0e018edf73c8895bfb58f63e29135.

Next important owner action is activation in Reminders and Android's own notification/exact-alarm permission screens, followed by one screen-closed reminder acceptance test. Saving schedules alone does not enable delivery. This record does not claim owner acceptance, real reboot/deep-idle behavior, or a new voice quality test. Continue useful standalone task integration only after that acceptance; final app design remains last.

Automated read-only GUI review could not obtain a hierarchy from uiautomator. No control, schedule, permission or owner content was changed/printed/saved; `read_only_ui.json` records this limitation. Owner review remains necessary; no GUI pass is claimed.

## Owner activation — confirmed 2026-12-03

Owner reported “Background reminders enabled” and reconnected the phone. Read-only verification independently observed the enabled preference, allowed notification/exact-alarm app operations and an active foreground MiruConnectionService. Assistant changed no permission, schedule or voice setting. `owner_activation.json` records booleans only. Owner was asked to set the timezone through voice, create one two-minute drink-water reminder, then press Home and turn the screen off; delivery/notification acceptance is still pending. This does not establish reboot or deep-idle reliability.

## Owner screen-off delivery acceptance — passed 2026-12-03

Owner confirmed receiving the requested reminder after the instructed Home/screen-off steps. Read-only authenticated loopback GET `/api/reminders` uniquely identified the recent test reminder; its state was delivered and the exact account-scoped native notification receipt was persisted. Delivery timestamp equalled the scheduled due timestamp (0 seconds late at stored second precision). Credentials and unrelated reminder content remained only in memory; assistant neither created nor changed the reminder. Evidence: `owner_delivery_acceptance.json`. No additional voice audition or app change was needed. Phase 49's standalone reminder acceptance is complete; no claim of physical reboot or deep-idle qualification follows.
