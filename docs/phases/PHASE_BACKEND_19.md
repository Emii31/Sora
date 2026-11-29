# Backend phase 19 — Core memory correctness

Starting checkpoint: `568161a782bde9f516e6c6a8f03dfeb817044a79`. Status: verified in isolated backend tests, 2026-11-29.

The owner confirmed backend work should continue and app design stays at the end. No Android, desktop, template, avatar or packaging changes in this phase.

## Changes

- GET `/api/core-memory` returns exact saved content, English titles, per-block revision and size limit. Legacy files start at revision zero.
- PATCH `/api/core-memory/<human|persona>` accepts `content` and integer `expected_revision` using existing account authentication. Stale edits return 409; malformed/oversized edits return 400. An empty string explicitly clears that core block.
- Atomic same-directory replacement and flushed writes preserve the previous complete file on failed writes/rename. Revisions are stored alongside existing block metadata; existing value readers keep their contracts.
- Persona generation and compaction reject output if the block changed while a model request was running. Explicit edits advance revisions even when content is identical.
- Startup preserves short relationship memories and intentionally cleared blocks instead of reseeding them.

## Verification

`DATA_DIR=<disposable directory> PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_core_memory_edits.py tests/test_core_memory_limits.py tests/test_shared_memory_backend.py tests/test_persona_writer_state.py tests/test_persona_writer_v3_schema.py tests/test_fast_local_chat.py tests/test_auth_delete.py`

Exit 0: 83 passed, 1 optional live-model test skipped. Covers actual Flask account isolation and conflicts, actual persona worker rejection of stale generation, disk rename failure cleanup, and a fresh Python process reading persisted corrections. No live model/device claims.

## Limits and follow-up

Clearing a core block does not erase chat history, archival slots or prevent later learning from existing conversations. It is not a global forget operation. Revisions serialize workers inside the existing single backend process; independent phone/laptop replicas still need a synchronization protocol. Paired remote-device permissions are unchanged; this new mutation uses the standalone account credential.

Audit found the sleep agent's pending chat queue is volatile, debounced for 180 seconds and processed by a persona writer after four batches. Backend phase 20 will persist and recover pending work. No claim that every ordinary chat becomes durable long-term memory immediately.
