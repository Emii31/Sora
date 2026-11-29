# Backend phase 25 verification

Starting checkpoint: f76fe45ef16c92d4cca43d3a47299d84117e7da9. Date: 2026-11-29.

## Regression

Set DATA_DIR to a fresh temporary directory and PYTHONPATH=., then run:

```bash
.venv/bin/python -m pytest -q tests/test_memory_sync_datasets.py tests/test_memory_replica.py tests/test_memory_sync_api.py tests/test_memory_sync_cli.py tests/test_notes_api.py tests/test_notes_chat.py tests/test_journal.py tests/test_shared_memory_backend.py tests/test_core_memory_edits.py tests/test_persona_writer_state.py tests/test_pending_memory.py tests/test_auth_delete.py tests/test_private_pairing_listener.py tests/test_device_pairing.py tests/test_android_embedded_shell.py tests/test_local_single_device_mode.py tests/test_fast_local_chat.py
```

Final exit 0: 200 passed, 1 optional live-model skip. This includes 25 dataset cases, 21 core protocol cases, 5 CLI cases and existing authentication, storage, notes, journal, memory and embedded-shell regressions. No test functions deleted.

## Separate-process HTTP qualification

```bash
.venv/bin/python scripts/qualify_memory_datasets.py --output docs/verification/backend_25/http_qualification.json
.venv/bin/python scripts/qualify_memory_sync.py --output docs/verification/backend_25/core_compatibility.json
```

Both final executions exited 0. Used separate disposable account roots, local loopback HTTP, real authentication and CLI. Synthetic inputs only; temporary data and processes removed after completion. Loopback socket execution required the authorized sandbox exception. Curator inference was disabled only in the qualification fixture; no model was started.

## Other checks

Python py_compile on changed backend modules and scripts: exit 0. memory_sync.py --help: exit 0. git diff --check passed. Initial wrong journal test filename caused pytest exit 4 without execution; corrected to test_journal.py. Installed Android behavior, automatic device transport, global forgetting and legacy data migration remain unverified/outside this phase.
