# Backend phases 22–24 verification

Date: 2026-11-29. Starting checkpoint: 7cd4ac53ccc20855c6f3e98c61321d3c0c058133.

## Automated regression

Run with DATA_DIR set to a fresh disposable directory and PYTHONPATH=.

```bash
.venv/bin/python -m pytest -q tests/test_memory_replica.py tests/test_memory_sync_api.py tests/test_memory_sync_cli.py tests/test_persona_writer_state.py tests/test_core_memory_edits.py tests/test_pending_memory.py tests/test_shared_memory_backend.py tests/test_core_memory_limits.py tests/test_persona_writer_v3_schema.py tests/test_care_engine_persona.py tests/test_auth_delete.py tests/test_local_single_device_mode.py tests/test_android_embedded_shell.py tests/test_fast_local_chat.py tests/test_device_pairing.py tests/test_private_pairing_listener.py
```

Exit 0: 179 passed, 1 optional live-model test skipped. New tests: 20 protocol, 9 authenticated API, 3 CLI. No real model calls.

## Real HTTP/process qualification

```bash
.venv/bin/python scripts/qualify_memory_sync.py --output docs/verification/backend_22_24/http_qualification.json
```

Final exit 0, all reported checks true. Two separate Python processes and account roots, actual HTTP/authentication/core storage/CLI, duplicate import, conflict/resolution, disconnected edit and deletion/restart/stale replay. Synthetic inputs and disposable credentials only. Initial socket sandbox restriction required authorized loopback execution; one test replay-source fixture was corrected before the successful run.

Python py_compile on memory_replica.py, memory_sync_api.py and both scripts exited 0. CLI --help exited 0. No installed Android, app GUI, voice, remote transport, notes, archive or full-account sync claim.
