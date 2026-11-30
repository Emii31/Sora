# Backend phase 28 verification

Date: 2026-11-30. Starting checkpoint: a8f5da84714b4a5dedae1456f28e87c9a14597c9.

## Isolated regression

With DATA_DIR=$(mktemp -d /tmp/sora-phase28-regression-XXXXXX) and PYTHONPATH=.:

```bash
.venv/bin/python -m pytest -q tests/test_sync_control.py tests/test_replica_enrollment.py tests/test_replica_enrollment_api.py tests/test_enroll_paired_memory_cli.py tests/test_replica_transport.py tests/test_replica_transport_api.py tests/test_sync_paired_memory_cli.py tests/test_manage_private_pairing.py tests/test_device_pairing.py tests/test_private_pairing_listener.py tests/test_memory_replica.py tests/test_memory_sync_api.py tests/test_memory_sync_cli.py tests/test_memory_sync_datasets.py tests/test_notes_api.py tests/test_journal.py tests/test_shared_memory_backend.py tests/test_auth_delete.py tests/test_local_single_device_mode.py tests/test_android_embedded_shell.py tests/test_pending_memory.py tests/test_core_memory_edits.py tests/test_persona_writer_state.py tests/test_fast_local_chat.py > docs/verification/backend_28/test_results.txt 2>&1
```

Exit 0: 284 passed, 1 optional live-model skip. An earlier new revocation test expected HTTP 200; corrected the test to the established 204 deletion response. No API behavior or existing test removed.

## Final targeted checks

After restricting malformed HTTP failures to non-retryable and validating conflict counts, used a fresh DATA_DIR and PYTHONPATH=.:

```bash
.venv/bin/python -m pytest -q tests/test_sync_control.py tests/test_sync_paired_memory_cli.py tests/test_replica_transport.py tests/test_replica_transport_api.py tests/test_replica_enrollment.py > docs/verification/backend_28/final_targeted_results.txt 2>&1
```

Exit 0: 74 passed. Covers lost push response after accepted write, retry without duplicates, grant revocation between attempts, exhausted retries, Ctrl+C, no-network status, safe control-file permissions, overlap exclusion, invalid bounds, malformed responses, certificate failures, HTTP classification and content-free status.

## Real TLS/process qualification

```bash
.venv/bin/python scripts/qualify_replica_transport.py --output docs/verification/backend_28/tls_qualification.json
```

Exit 0, authorized disposable loopback binding. Independent backend processes, actual sync CLI, four datasets, synthetic records and temporary certificates/profiles. Offline attempts stop at three; notes remain usable; restart/manual retry converges; conflicts require review; revoked token stops at attempt one with five configured. Wrong CA/hostname remain rejected. Only sanitized boolean report saved. No physical phone/LAN test, native app integration, production data access or daemon enabled.

## Other checks

```bash
.venv/bin/python -m py_compile sync_control.py replica_transport.py scripts/sync_paired_memory.py scripts/qualify_replica_transport.py
.venv/bin/python scripts/sync_paired_memory.py --help
git diff --check
python3 scripts/check_history_append_only.py a8f5da84714b4a5dedae1456f28e87c9a14597c9
```

Compilation, help and whitespace exit 0. History checked before checkpoint. Targeted changed/new file review checked for tokens/private key material without exposing matches. Publication remains dependent on normal authenticated origin-only Git push; no embedded conversation credential used.
