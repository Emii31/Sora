# Backend phase 21 — Preserve accumulated persona work

Starting checkpoint: `585dc4999d2ab27098532ee7db7c55cef2803b08`. Status: verified in isolated backend tests, 2026-11-29.

## Changes

- Failed persona inference retains accumulated dialogue and slot/event summaries. The previous reset-on-failure behavior is removed.
- Retried persona generation backs off from five minutes to at most one hour. Retry eligibility and failure counts are saved alongside existing metadata. Subsequent authenticated requests or completed chat batches resume eligible work; no continuously running phone background service is claimed.
- Successful generation consumes only its captured input snapshot. Conversations and proactive outcomes recorded during the model call remain pending.
- A per-account worker guard prevents duplicate concurrent persona requests. Stopped workers do not apply later generated output.
- Failed/conflicting core-block updates preserve pending work instead of recording success.
- GET `/api/memory-processing` now also returns account-scoped persona pending-batch count, failure count, retry eligibility timestamp and worker state, without dialogue contents.

## Verification

`DATA_DIR=<disposable> PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_persona_writer_state.py tests/test_core_memory_edits.py tests/test_pending_memory.py tests/test_shared_memory_backend.py tests/test_core_memory_limits.py tests/test_persona_writer_v3_schema.py tests/test_care_engine_persona.py tests/test_auth_delete.py tests/test_local_single_device_mode.py tests/test_android_embedded_shell.py tests/test_fast_local_chat.py`

Exit 0: 138 passed, 1 optional live-model test skipped. Tests exercise the actual persona-worker callback with a model stub, concurrent arrivals, duplicate worker suppression, failed-model retention, stored backoff, core-memory conflicts and account-isolated processing-status responses. No live inference or installed Android deployment claimed.

## Boundaries

Existing bounded persona-state truncation still applies. Queue delivery remains at least once; a crash between a memory side effect and acknowledgment may replay work. Full erase/forget semantics and independent phone/laptop replica synchronization remain separate backend work. Core-block clearing does not erase archives/history.

No app, avatar, template, voice model or packaging changes. Next backend milestone: define and qualify independent phone/laptop account-memory synchronization, beginning with identity mapping, revisions, tombstones and conflict behavior. UI remains deferred.

## Publishing

Earlier completed backend checkpoints exist locally. Normal push failed on sandbox DNS; the authorized network retry reached GitHub but failed because no usable HTTPS credential was available (`terminal prompts disabled`). Nothing was force-pushed; upstream was untouched. Do not use tokens pasted into conversation. GitHub publication remains pending authenticated access.
