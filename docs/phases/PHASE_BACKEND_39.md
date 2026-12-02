# Backend/native phase 39 — Selected-contact import and name-aware review

2026-12-02. Baseline 1c23a1f6ce685daa7eb0f154c066a118b88c22ad. Status: verified functional scope; secure-window diagnostic limitation.

Implemented an explicit /contacts add native entry, same-local-app origin/profile validation, owner access probe, selected phone-row validation and explicit review/save form. No blanket contact permission or address-book scan. New native phone reviews display the immutable recipient name alongside the exact number.

Initial Java/unit build and 67 backend/frontend tests passed. The initial full APK command was not executed because automatic approval review hit a usage limit; no unsafe action was found or approval bypassed. After owner continuation, the same reviewed build was accepted and is running. The synthetic provider/test case exists, and the remaining harness/tests are being completed. Real contacts and the approved voice app have not been accessed or changed.

Next: complete cached APK/test builds, inspect permissions/artifacts and qualify against only the test provider with picker/dialer intents intercepted. Record device readiness and limitations separately.

## Final verification — 2026-12-02

Completed exact `/contacts add` native dispatch, local-origin/profile/owner checks before the selected-row read, explicit editable review and idempotent save. The native phone review displays the immutable recipient label and full target number. No address-book permission, bulk query, contact replication or automatic calling/sending was added. HTTP 201 is accepted only for selected-contact creation; other protocol responses remain restricted.

Verification: 97 earlier backend/frontend tests, 74 final selected tests, 21 Android unit tests, cached offline APK builds and two physical Motorola functional tests passed. The physical tests use only a test-APK synthetic provider, intercepted picker/dialer intents and disposable packages. Import cancel, malformed/denied/multirow results, account change, explicit save, named review, process restart and refusal to reopen a released request all passed. No real contacts/provider, real picker/dialer or approved voice private data was accessed. Temporary apps removed; voice APK fingerprint unchanged.

Limitation: the phone did not retain FLAG_SECURE on the actual dialog windows, including a direct addFlags/setFlags probe. Four earlier attempts stopped before Save on this extra assertion. Production still requests the flag on Activity/dialog windows. This additional screenshot-protection diagnostic was separated from the mandatory consent/account/exact-row/save checks and remains an explicitly failing test, not a claimed pass. No OS setting was changed and no cause was established. This phase does not establish screenshot/recording protection.

Canonical evidence and exact reproduction commands: docs/verification/backend_39/EVIDENCE.md and motorola_contact_selection.json. Earlier failed attempts are preserved outside Git under recovery/backend_39/device_logs* with a sanitized summary in the canonical evidence. Final app design and the approved voice are unchanged.
