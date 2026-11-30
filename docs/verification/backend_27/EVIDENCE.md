# Backend phase 27 verification

Date: 2026-11-30. Starting checkpoint: f373290cbf6093f3805e0d10bbdedbaaec9e28db.

## Selected regression

With DATA_DIR set to a fresh temporary directory and PYTHONPATH=.:

```bash
.venv/bin/python -m pytest -q tests/test_replica_enrollment.py tests/test_replica_enrollment_api.py tests/test_enroll_paired_memory_cli.py tests/test_replica_transport.py tests/test_replica_transport_api.py tests/test_sync_paired_memory_cli.py tests/test_manage_private_pairing.py tests/test_device_pairing.py tests/test_private_pairing_listener.py tests/test_memory_replica.py tests/test_memory_sync_api.py tests/test_memory_sync_cli.py tests/test_memory_sync_datasets.py tests/test_notes_api.py tests/test_journal.py tests/test_shared_memory_backend.py tests/test_auth_delete.py tests/test_local_single_device_mode.py tests/test_android_embedded_shell.py tests/test_pending_memory.py tests/test_core_memory_edits.py tests/test_persona_writer_state.py tests/test_fast_local_chat.py
```

Exit 0: 251 passed, 1 optional live-model skip. New tests: 10 enrollment/library cases, 7 enrollment API cases, 2 enrollment CLI cases and an issuer CLI case. Existing test functions preserved.

## Real TLS/process qualification

```bash
.venv/bin/python scripts/qualify_replica_enrollment.py --output docs/verification/backend_27/tls_qualification.json
```

Final exit 0. Actual issuer/fingerprint/enroll/resume/sync commands; disposable independent backend processes and test certificates; no production data. Verified single use, private output, no early memory exchange, managed CA copy, existing-profile preservation, wrong-fingerprint rejection before redemption and hostname rejection before an HTTP enrollment request. Simulated post-redemption verification interruption in one child process, then resumed in a fresh CLI process with unchanged credential and device count. Subsequent four-dataset synchronization passed. Loopback binding used the authorized sandbox exception.

## Other checks

py_compile on changed modules/scripts and both CLI help commands passed. Targeted secret checks and whitespace checks passed. Append-only history is checked before each checkpoint. Physical phone/LAN, native encrypted-profile integration, model inference and background scheduling were not tested or enabled. Raw invitations, credentials, keys and profiles stayed in temporary directories and were removed; only sanitized qualification flags are committed.
