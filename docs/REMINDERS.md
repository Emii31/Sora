# One-shot reminder backend

This phase saves reminders and provides a delivery-consumer API. It does not install phone alarms, display notifications, speak reminders or wake a stopped Android app. Phone delivery will use these contracts during native integration; the laptop is not a required authority in the data model.

## Chat use

Send these through the existing authenticated chat endpoint:

```text
/reminder timezone Asia/Dhaka
Remind me tomorrow at 9 AM to drink water
/reminder add Asia/Dhaka 2026-12-10 09:30 | Call the dentist
/reminder list
/reminder read REMINDER_ID
/reminder edit REMINDER_ID CURRENT_REVISION Asia/Dhaka 2026-12-11 10:00 | Call the dentist
/reminder cancel REMINDER_ID CURRENT_REVISION
```

The explicit command path works without model inference, including fast chat mode. The bounded natural-language form accepts today/tomorrow, AM/PM and a `to ...` title. It requires a saved IANA timezone and asks for clarification on unsupported or ambiguous requests instead of claiming to have scheduled them. Explicit dates use 24-hour time. List/read returns the ID and revision needed to edit or cancel.

The existing agent tool registry also discovers `manage_reminders` for create/list/read/edit/cancel in tool-enabled conversations. The tool requires account context and uses the same store. It cannot send or acknowledge notifications. No reminder command is added to model chat history in this phase; its structured result is returned directly, consistent with existing note commands.

## Owner and paired-phone API

All endpoints require the existing account bearer; paired-phone access follows existing verified-TLS and revocation rules. Replica-only enrollment tokens remain excluded. Responses are `Cache-Control: no-store`.

| Method and route | Input or result |
| --- | --- |
| POST `/api/reminders` | `title`, `local_time` (`YYYY-MM-DD HH:MM`), `timezone`; optional `fold`, `commitment_id`; returns 201 |
| GET `/api/reminders?offset=0` | Up to 50 reminders and `next_offset`, including completed/cancelled records |
| GET `/api/reminders/ID` | Full public reminder and revision |
| PUT `/api/reminders/ID` | Current `revision`, `title`, `local_time`, `timezone`, optional `fold` |
| POST `/api/reminders/ID/cancel` | Current `revision` |
| POST `/api/reminders/deliveries/claim` | Empty JSON object; up to 10 due deliveries |
| POST `/api/reminders/ID/ack` | `delivery_id`, `lease_token` from claim |

Unknown JSON fields are rejected; JSON bodies are limited to 16 KiB. Stale revisions/leases or terminal-state edits return 409; another account sees 404. Invalid/past dates return 400. Scheduling uses explicit IANA zones, not the server's implicit local zone. Nonexistent DST times are rejected; repeated times require `fold: 0` (first occurrence) or `fold: 1` (second). Existing schedules retain their UTC instant and original timezone when account timezone settings later change. The runtime needs IANA timezone data; Android packaging validation is deferred.

## Commitment integration

An optional `commitment_id` links an existing unfinished commitment returned by the current commitments API. No duplicate commitment is created and no existing Markdown is migrated or rewritten. Before claim and acknowledgement, the backend checks whether a linked commitment is still unfinished. Completed or deleted linked tasks cancel that schedule. This does not recall a notification already handed to a consumer; completion can race with display. Standalone reminders do not require a commitment.

## Delivery protocol

Schedules live in account-private `reminders.sqlite3`, with transactions and revision checks. States are scheduled, leased, delivered or cancelled. Pending schedules survive restart and are eligible even if their due time passed while the backend was stopped. Claim reserves a delivery for 60 seconds; another consumer cannot claim it while the lease is valid. The lease is bound to the authenticated paired-phone ID, or the local owner consumer. Only a hash of the random lease token is stored.

After successfully displaying a notification, the future consumer acknowledges it. Acknowledgement is idempotent for the matching delivery/consumer/token, including after restart. Delivered/cancelled records never become due again. Expired leases can be reclaimed with a new token and the same `delivery_id`; stale acknowledgements are rejected. Editing invalidates outstanding leases and allocates a new delivery ID. Terminal reminders cannot be edited back into active schedules; create a new reminder explicitly.

Delivery is **at least once**, not exactly once. The native consumer must persist displayed delivery IDs and deduplicate retries when display succeeds but acknowledgement is lost. Acknowledgement must not happen before display succeeds. Editing/cancelling cannot undo an already displayed event. No automatic polling worker, daemon or Android alarm was enabled here; the final native consumer must poll/schedule work while permitted by Android.

Reminder schedules/leases are local to this account store and are not added to independent-replica synchronization. Native deployment must keep the phone authoritative for its notifications instead of enabling competing device schedulers. Legacy reminder JSON and proactive care behavior are unchanged. Existing account deletion/clear-all removes this account-local database along with other records. Recurrence, snoozing, automatic schedule changes when commitment deadlines change and native notification permission handling are later scope.

## Phase 30 native consumer implementation

The Android source now contains a reminder consumer in the existing user-enabled companion connection service. It checks every 15 seconds for local embedded accounts while the service is alive, checks notification/channel permission, posts an account/delivery-tagged notification, persists a private receipt and acknowledges the backend. Receipts suppress ordinary lost-ack repeats. Logout/account changes stop prior work. Connection enablement can request notification permission without enabling screen observation.

This source has Java policy tests and real Android SDK adapter compilation. Actual device notification behavior and the replacement APK remain pending; the installed voice prototype was not replaced. It is not an Android exact-alarm or force-stop/reboot guarantee. Future native packaging must preserve the approved voice libraries/models and verify notification permissions, background operation and service restart on the Motorola.

## Phase 30 device qualification completed

The native consumer has now passed actual Motorola tests in a temporary complete Python 3.12 app build: denied notification permission left due work pending; granting permission produced the expected notification through the background service; cancellation suppressed the other reminder; the receipt and delivered state survived app-process restart without posting again. The harness then removed both test packages and verified the approved voice app's APK fingerprint was unchanged, without accessing its private data.

This validates the implementation; it does not install a replacement daily-use voice app. Final combined-app packaging remains deferred. The existing-service/15-second polling limits above still apply; no force-stop/reboot wake or deep-Doze guarantee was added. Reproduction and safety guards: docs/verification/backend_30/COMPLETION_EVIDENCE.md.
