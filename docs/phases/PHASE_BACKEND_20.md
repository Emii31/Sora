# Backend phase 20 — Durable pending memory work

Starting checkpoint: `c7d7b84193b4dc621cd67cedae40af0705c59c7d`. Status: verified in isolated backend tests, 2026-11-29.

## Changes

The sleep agent now commits each pending chat entry to an account-local SQLite database before returning from enqueue. It claims ordered batches transactionally and acknowledges only completed processing. Interrupted in-flight entries recover on the next account session. A first authenticated backend request resumes existing work; no open app means no process running to do inference.

Transient failures retry on the existing 180-second debounce, up to the original four total attempts. Exhausted entries remain stored as failed, rather than silently discarded. Slot writer failure, failed slot writes and failed persona-batch persistence no longer count as success. Logout stops future timers; pending entries remain for the next sign-in.

GET `/api/memory-processing` returns only pending/running/failed counts for the authenticated account. POST with `{"action":"retry_failed"}` explicitly requeues failed entries. Existing remote paired-device permissions are unchanged. Standalone phone account credentials use normal account authentication.

## Verification

`DATA_DIR=<disposable> PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_pending_memory.py tests/test_shared_memory_backend.py tests/test_persona_writer_state.py tests/test_core_memory_edits.py tests/test_core_memory_limits.py tests/test_auth_delete.py tests/test_bugfix_batch.py -k 'not test_atomic_json_write'`

Exit 0: 90 passed, 1 deselected. Separate logout/user-isolation regression run: 56 passed, 1 deselected, six existing legacy return-value warnings.

New tests cover a fresh subprocess exiting after claiming work, restart recovery, acknowledgment, bounded retries and retained failures, concurrent enqueue, two-account isolation, missing user-context refusal, stopped workers, real slot-writer failure, persona-state disk failure, and authenticated status/retry routes.

An initial broader run produced 93 passed and one existing failure: `test_atomic_json_write` inspects only storage.write_json for literal `.tmp`, while the implementation delegates to storage._write_json. `git diff c7d7b84 -- storage.py` is empty; the failing assertion was unchanged. It is explicitly deselected above, not reported as a passing full suite.

## Limits and next work

Delivery is at least once. A crash after a memory side effect but before acknowledgment can replay that batch; exactly-once model writes are not claimed. SQLite ownership is one backend process per account. These changes do not prove Android deployment; no APK was rebuilt or installed.

The downstream persona writer still has legacy failure/reset behavior and can discard accumulated batches or newer arrivals. Backend phase 21 will repair that behavior before independent-replica synchronization. Core-block clearing remains scoped; global forgetting is separate.
