# Backend phase 26 verification

Date: 2026-11-29. Starting checkpoint: f7f5d345acee698b34c29f0e9a54cfff143e048f.

## Selected regression

With DATA_DIR set to a fresh temporary directory and PYTHONPATH=.:

```bash
.venv/bin/python -m pytest -q tests/test_replica_transport.py tests/test_replica_transport_api.py tests/test_sync_paired_memory_cli.py tests/test_manage_private_pairing.py tests/test_device_pairing.py tests/test_private_pairing_listener.py tests/test_memory_replica.py tests/test_memory_sync_api.py tests/test_memory_sync_cli.py tests/test_memory_sync_datasets.py tests/test_notes_api.py tests/test_journal.py tests/test_shared_memory_backend.py tests/test_auth_delete.py tests/test_local_single_device_mode.py tests/test_android_embedded_shell.py tests/test_pending_memory.py tests/test_core_memory_edits.py tests/test_persona_writer_state.py tests/test_fast_local_chat.py
```

Exit 0: 231 passed, 1 optional live-model skip. After the pairing-manager direct import-path fix, tests/test_manage_private_pairing.py and tests/test_sync_paired_memory_cli.py passed 6/6, exit 0.

## Real TLS qualification

```bash
.venv/bin/python scripts/qualify_replica_transport.py --output docs/verification/backend_26/tls_qualification.json
```

Final exit 0. Two disposable backend processes, per-origin test CA, real certificate and hostname verification, scoped pairing, actual binding/sync CLI and all four supported datasets. Verified incorrect CA/hostname rejection, repeated synchronization, process-offline local work, restart/retry, reviewed conflict resolution and revocation. Temporary keys, credentials and account data were cleaned up; no private material is in the report. Loopback socket execution used the authorized sandbox exception. No hardware, physical LAN or model inference tested.

## Other checks

Python compilation and both CLI help commands passed. The first direct manage_private_pairing.py --help failed with ModuleNotFoundError for desktop_paths; corrected root import path, then retested the CLI directly and in the TLS qualifier. Targeted repository secret scans for new transport modules/scripts passed. History append-only and whitespace checks are run before the checkpoint. Publication remains unverified until a usable GitHub credential is available.
