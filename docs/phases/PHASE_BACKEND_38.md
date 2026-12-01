# Backend phase 38 — Owner-selected contacts and named phone previews

2026-12-02. Baseline 922926378c0e8923d29e4ffccdcc551450e0aa03. Status: verified backend/API and deterministic registry tools.

Implemented explicit owner-selected contact CRUD, import UUID binding, revision checks, removal tombstones, exact Unicode name/alias lookup, masked candidates and ambiguity refusal. Lookup does not read the Android address book. Agents can prepare only one current exact match; explicit owner selection can resolve ambiguity. Existing phone draft/review/release semantics remain unchanged, with an additive recipient-label column included in new labelled digests while preserving legacy empty-label digests. Contact edits never retarget existing request snapshots.

Verification: 106 selected tests passed; real disposable HTTP/process-restart qualifier passed; isolated Python 3.12 contact lookup/labelled draft/release smoke passed. Tests include access controls, clear-all removal, concurrency, null-query bypass denial, stale selection, deletion replay, legacy migration and label tampering. No real contacts, Android provider, phone UI, model inference or communication accessed.

Next: phase 39 native owner-selected contact import and recipient-name review. The phase 37 native adapter still shows exact number/message only. Final app design, approved voice changes and daily-use packaging remain deferred. Commands and evidence: docs/verification/backend_38/EVIDENCE.md.
