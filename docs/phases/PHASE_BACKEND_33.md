# Backend phase 33 — Agent discovery and reviewed proposals

2026-12-01. Starting checkpoint: b091973ee83d1329c16a90b2f720c54a01a8a9d2. Status: verified backend/tools.

Added registered inspect_skills and propose_skill tools for existing tool-enabled chat. Capabilities remain text.checklist and notes.checklist. New or changed payloads create immutable pending versions; identical proposals preserve existing approval and disablement. Agent tools never execute a skill, approve a proposal, install code or extend capabilities.

The server captures direct-loopback/full local-owner bearer authority in internal pending-message metadata after persistence and broadcast. Worker context restoration clears prior authority, and every message in a batch must carry verified authority for that account. Account identity alone, paired credentials, missing credentials, remote transport, mixed batches and proactive contexts cannot borrow owner permission. Account status/type are checked again at tool invocation. Tokens are never copied into pending metadata or chat history.

Verification: 80 selected tests passed, one optional live-model test skipped. Real disposable HTTP authentication, background threads and registry handlers verified pending proposals, inspection, invalid approval fields, mixed-batch denial, restart/duplicate preservation of owner disablement and changed-version pending state. No notes were created. This qualifier adds a fixture route only inside a temporary server process; production app routes are unchanged.

No live LLM tool-choice quality, final app UI, phone build or voice changes were tested. Commands and canonical evidence: docs/verification/backend_33/EVIDENCE.md. Next: owner review/use of the bounded skills before expanding their capability surface.
