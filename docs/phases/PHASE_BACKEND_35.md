# Backend phase 35 — Compact local skill drafting

2026-12-02. Baseline a280c1f70ce53a908f92d42e6e00f62b2bba0edc. Status: verified backend/authenticated route with actual local model.

Implemented /skill draft CAPABILITY plus newline/request for the two existing declarative checklist capabilities. Dedicated compact prompt, local-only actual client destination check, capability-specific constrained JSON, bounded request/completion/timeout and existing strict proposal validator. Owner authority is checked before and after inference. New versions remain pending; existing approval/control/deduplication rules are unchanged. No code execution, capability imports or auto-approval.

Verification: 88 selected tests passed. Initial real note/unsupported cases passed but malformed text-only draft was rejected (502, no save). Retained that evidence, constrained generation to capability-specific schemas and qualified all three actual local model/authenticated chat cases successfully: 23.01s note, 18.02s text, 9.61s unsupported. No notes/history created. The formerly failing text case is also checked against final endpoint-guard code. Commands and evidence: docs/verification/backend_35/EVIDENCE.md.

The compact path does not qualify the full companion prompt or change ordinary fast chat, app design or approved voice. Physical phone deployment and final native skill review controls remain deferred. Next: useful phone task capability/integration work rather than repeated voice or benchmark tuning.
