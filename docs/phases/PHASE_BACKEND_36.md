# Backend phase 36 — Phone-local communication requests

2026-12-02. Baseline 5d8b9214d0a05c162b606e30b4b44a039e06bb35. Status: verified backend/API.

Added durable phone-local call/SMS previews and owner lifecycle alongside unchanged legacy laptop-paired in-memory drafts. Exact payload/digest, UUID retry binding, revisioned explicit confirmation, expiry/cancel and at-most-one release descriptor. Added a pending feed, explicit local chat and prepare-only agent tool. No call/text execution, model route changes, final UI or voice modifications.

71 selected tests passed, including legacy paired draft/reminder regressions and access controls. Real disposable HTTP backend/process restart qualifier passed persistence, unconfirmed denial, one-time release after restart and cancellation/expiry. No phone launch, call or SMS occurred. See docs/verification/backend_36/EVIDENCE.md and docs/PHONE_ACTIONS.md.

Next: phase 37 native notification review and dialer/SMS composer adapter, with physical-device status reported separately.
