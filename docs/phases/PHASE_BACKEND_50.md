# Phase 50 — Reviewed standalone phone requests through voice

2026-12-03 start; 2026-12-04 acceptance. Status: verified. Automated/physical qualification, guarded daily deployment and owner call-preparation/review/cancel acceptance passed. Baseline: 57ab316761b13cef987778cd2b4148dbc52791de. Phase 49 owner screen-off reminder acceptance passed. Approved synthesis, ASR/native binaries and reminder behavior remain frozen.

Connect bounded spoken preparation of calls/SMS to the existing exact saved-contact resolver, draft store, completed-voice result protocol and native review/handoff activity. Preparing never confirms, releases, calls or sends. Missing/ambiguous contacts and ambiguous SMS delimiters must refuse instead of guessing. No raw-number dictation, model-based recipient selection or spoken approval. Preserve owner-only loopback authority, contact revisions, immutable payloads, one-time release and the existing typed CLI contracts.

Add functional Phone requests entry to the current daily test screen: view pending requests, explicitly open the existing exact review, and explicitly open the existing selected-contact picker/save workflow. No address-book scan, READ_CONTACTS, automatic picker launch, new background consumer or final visual design. All test external intents must be intercepted; real contacts/calls/messages stay untouched. Qualify in a fresh disposable APK on a separate port, then guarded daily update with unchanged approved voice/model bytes and private backup. Real owner contact selection/acceptance is a later important manual step.

Keep final design, desktop, Wi-Fi/multi-device and voice auditions deferred. Record exact commands/results and limitations before origin-only publication.

## Implemented and qualified

Added `spoken_phone_tasks.py` and narrow dispatch in `spoken_tasks.py`. Exact saved-contact call/text preparation and pending-count requests use the existing owner-only command/store and completed-voice reply contracts. SMS delimiter ambiguity and optional recognition comma are checked against exact saved matches; message whitespace/newlines are preserved. Missing/ambiguous recipients, invalid operations, contact revision races, storage failures and guest authority refuse without model inference or automatic communication. Typed CLI semantics and speech history-failure no-reexecution behavior remain intact.

Functional `PhoneRequestsActivity` lists pending requests, explicitly opens the pre-existing exact review/cancel/handoff activity, and provides an explicit selected-contact entry. No new polling service, communication/contact permission, real-address-book scan or final visual design. Account change closes the request list. Existing screenshot/secure-window limitation is not fixed or claimed.

108 Python regression tests passed; 26 Android JVM tests passed. Actual Motorola test on isolated port 15050 exercised real voice routes, selected-contact entry cancelled before the OS picker, exact recipient/number/message review, persisted cancellation, intercepted ACTION_DIAL/ACTION_SENDTO and released states, and list closure after credential change. No calls/messages, real contacts, voice model or microphone access in the test. Temporary APKs removed; daily APK unchanged and not force-stopped during qualification.

An initial new whitespace-preservation test failed because the SMS structural delimiter consumed body-leading spaces; corrected to consume one structural character and reran the expanded suites successfully. Initial failure logs (synthetic fixture data) are outside Git; canonical evidence is the final passing log. Candidate SHA-256: `baf6160cbe8f7694b6fb698a5afcd7857937ac2c782294ba0196f7e9f24df51e`. Identity/signer, all 28 native libraries, complete model manifest, exact packaged Python source and normal port 5001 verified.

First guarded deployment attempt refused before backup/install when the existing voice Activity could not remain foreground because the phone was in use. Owner then confirmed phone availability; guarded retry is in progress. No readiness guards were bypassed or voice settings changed. Owner selected-contact and voice prepare/review/cancel acceptance remain pending. No real call or message is needed for that acceptance.

Evidence: `docs/verification/backend_50/{backend_tests.txt,android_unit_results.json,motorola_requests.json,candidate_preflight.json,secret_scan.json}` and guarded deployment receipt once complete. Exact commands are in `COMMANDS.md` there. Phase-start backup: `/mnt/data/Companion/recovery/backend_50/before/`; frozen APKs/raw synthetic logs stay under external recovery, never Git. Publication must be origin-only after history-prefix and staged diff checks.

## Guarded daily deployment — passed

Owner confirmed foreground availability after the preflight refusal. Guarded retry exited 0: verified private backup, in-place install, unchanged private data immediately after install, matching account/history/core afterward, exact 28-library/model-manifest preservation and ready native voice bridge. No uninstall, data clear, ASR replacement, new microphone test or real contact access. Candidate SHA-256 remains baf6160cbe8f7694b6fb698a5afcd7857937ac2c782294ba0196f7e9f24df51e. `promotion.json` records preservation results. Read-only post-update checks confirmed the owner's reminder opt-in and foreground service remain active (`reminders_preserved.json`); no fresh reminder was created.

Next important manual boundary: owner chooses and confirms one real contact through the native picker, optionally adds a unique English alias, then tests voice preparation and exact review/cancel. Assistant will not choose/read real contacts for them, and no actual call/message is required. This acceptance remains pending. The phase has not changed the approved voice or performed final app design.

## Owner selected-contact readiness — 2026-12-04

Owner confirmed saving the chosen contact. Read-only app-level masked lookup of the requested test alias independently returned one exact match. Assistant did not query the OS address book, create any draft, or print/save raw contact data or credentials. Evidence: `owner_contact_readiness.json`. Requested one owner-spoken call-preparation phrase, exact native review and Cancel request without opening the dialer. Live voice/review/cancel acceptance remains pending; no claim of a completed call or message.

## Owner call review/cancel acceptance — passed 2026-12-04

Owner confirmed the correct contact appeared after the requested voice-preparation/review/cancel steps. Read-only verification found the latest matching saved-contact call request cancelled, with no release timestamp. Assistant did not create, modify or release any request, access the OS address book, or save/print raw contact data or credentials. Evidence: `owner_review_acceptance.json`. Phase 50's owner acceptance is complete. This does not claim a real call/SMS was sent or that a live owner SMS was separately tested; synthetic SMS exact-review/intercepted handoff was qualified earlier.
