# Backend phase 40 — Named phone draft commands

2026-12-02. Starting checkpoint: d0172baebe1d7be9e28222b1454cdeeb0b709fc3. Status: verified backend scope.

## Implemented

The existing owner-local chat command handler now supports `/phone local lookup EXACT_NAME` and `/phone local contact call|sms REQUEST_UUID EXACT_NAME`. Names may contain spaces or an explicit saved Unicode alias. SMS text follows the first newline and is preserved exactly. Lookup returns existing masked candidates and never creates a request. Preparation requires exactly one current exact name/alias match, then rechecks its ID/revision/query through the existing contact resolver. No model call, guessed contact, automatic approval, release or sent communication. Existing exact-number commands and review lifecycle remain intact. Retries use the same UUID and refuse changed payloads rather than retargeting.

## Verification

70 selected tests passed, including 14 new parameterized named-command cases and existing phone/contact regressions. Tests execute the actual authenticated Flask chat route with the model entry point forced to fail if called. Cover exact/full/Unicode names, exact SMS whitespace, retry snapshots after contact edits, missing/partial/ambiguous names, racing revision failure, malformed UUID/body/operation, removal, guest/remote/query-token/attachment refusal and unchanged chat history. Real disposable HTTP/process restart qualifier passed: masked lookup, persisted draft and identical retry, exact multiline SMS, ambiguity refusal, no chat history writes. Canonical commands/results: docs/verification/backend_40/EVIDENCE.md.

No Android rebuild/device run is claimed for phase 40; phase 39 already qualified the native name-aware review against a synthetic provider. New backend commands are source-tested and require later embedded packaging to reach a daily-use app. Approved voice, final app design, camera, OS settings and real address book unchanged. Screenshot protection remains unverified as recorded in phase 39.

## Next boundary

Assess remaining backend-to-phone capability gaps against the project brief before more UI work. Native encrypted memory-sync enrollment/foreground reconnect and final combined voice/backend packaging remain open; no extra voice tuning or final design authorized by this phase. Real contact/provider behavior requires an explicit owner-selected test rather than bulk address-book access.

## Publication

638a0c818972df03388b56f2a418441c8b91b8be pushed to origin/main and matched live remote. No upstream activity.
