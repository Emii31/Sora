# Backend phase 32 — Explicit owner skill chat

2026-12-01. Starting checkpoint: 9c81594bec592bd3fc38be1effe6a31ec5a1ef2f. Status: verified backend/API.

Added /skill list, read, preview and run commands through the existing authenticated chat route. Shared execution and preview helpers preserve the owner API's exact digest/version/approval/control checks. Note runs require a stable request UUID. No model execution, automatic approval, new remote authority or history injection. Paired/guest/query-token access is rejected; remote launcher forwarding and attachments are rejected. Ordinary mentions keep their normal chat path.

Verification: 68 selected tests passed; real disposable HTTP chat qualified pending rejection, explicit fixture-owner approval, real note creation, restart-safe replay, disabled rejection and unchanged chat history without any model configured. App/phone/voice/design untouched.

Next: allow the tool-enabled agent to discover and request pending declarative skills, without granting approval or arbitrary code execution.
