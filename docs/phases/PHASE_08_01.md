# Phase 8.1 — Skill inventory and owner review design

## Current execution paths

| Surface | Finding |
| --- | --- |
| `tools/__init__.py` | The built-in registry imports Python modules in `tools/` and instantiates tool classes. Imports run with the backend's permissions. The directory belongs to the application checkout. |
| Built-in tools | `add_commitment` and `complete_commitment` write commitment files. `archival_memory_search` reads account memory. `look_at_screen` can attempt fresh capture and vision analysis, then falls back to recent observations. |
| Chat and proactive delivery | Full chat uses registry handlers. The proactive tool selector has an explicit two-tool list for read-only delivery. Its unrestricted and older proactive paths can use the full registry. The synchronous chat path can retain handlers when the tool schemas are omitted. Future capability restrictions need to govern callable handlers. |
| MCP | The optional server adapter can expose the built-in registry when launched separately. The proxy wrapper exists, but the referenced loader is absent and the tracked MCP configuration is empty. The project environment has no FastMCP installed. |
| Laptop commands and private phone | `/note` and `/phone` use explicit request routes and their existing account permissions. They do not use the model's built-in tool registry. |

## Proposed first skill

Start with a checklist formatter that takes text the owner supplies and returns a Markdown checklist. Use one fixed, reviewed built-in formatter with bounded input and output. Its proposal is versioned data containing a name, description, supported capability and allowed settings. The formatter needs no home-directory, memory, device, subprocess or network access. The owner can choose separately whether to save its output as a note.

A proposal can be drafted for review when the owner requests it. Its content remains in a local account-scoped proposal store. It cannot add imports to the built-in registry or edit the active checkout. Source changes and introduced dependencies remain ordinary development work with a reviewed diff and normal Git history.

## Review and activation sequence

1. **Propose.** Validate the data against a versioned, closed schema. Assign an immutable version and digest. Reject unsupported capabilities or settings. The proposal remains pending.
2. **Review.** Show the exact version, supported inputs, output and side effects with a synthetic example. Keep personal content out of this preview unless the owner explicitly supplies it.
3. **Approve.** Require a separate explicit action from the authenticated laptop owner for that version and digest. Record the decision without copying inputs, outputs or credentials into the audit history. An amended proposal needs a fresh review.
4. **Invoke.** A future explicit owner command resolves only an active, approved version and runs its fixed capability. Registry discovery, model-generated tool calls, proactive turns, and paired-phone access do not activate skills.
5. **Disable or restore.** Disablement blocks new invocations. The owner can explicitly select an earlier approved version. Preserve immutable versions and decisions for review.

Phase 8.2 should implement only the proposal schema and storage boundary. Tests should verify bounds, rejection of unsupported capabilities and arbitrary fields, per-account owner scoping, and that a pending proposal creates no executable handler. Approval, invocation and rollback should follow as separate verified slices. This inventory did not install or execute a skill.

## Verification

- Loaded the registry in a disposable `DATA_DIR` with `PYTHONPATH=. .venv/bin/python -B -`. Verified the four names above, identical proactive schema and handler names for `none`, `allow_readonly`, and `allow_all`, an empty MCP configuration, and no installed FastMCP. Used a stub provider configuration. No tool handler, model, MCP service, or capture path ran.
- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_agent_modes_attention.py tests/test_chat_preflight_routing.py tests/test_notes_chat.py tests/test_phone_drafts.py`. 45 passed, exit 0.
