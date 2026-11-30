# Backend phase 29 verification

Date: 2026-11-30. Starting checkpoint: bbe8dd6522a28001f14bea4699e929a71b8151d5.

## Selected regression

```bash
DATA_DIR=$(mktemp -d /tmp/sora-phase29-final-XXXXXX) PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_reminders.py tests/test_reminders_api.py tests/test_notes_api.py tests/test_notes_chat.py tests/test_commitment_id_stability.py tests/test_commitment_dedup.py tests/test_parse_commitments_filter_completed.py tests/test_replica_enrollment_api.py tests/test_replica_transport_api.py tests/test_auth_delete.py tests/test_android_embedded_shell.py tests/test_fast_local_chat.py > docs/verification/backend_29/test_results.txt 2>&1
```

Exit 0: 115 passed, 1 optional live-model skip. New reminder unit/API tests include real existing commitment creation/completion, account isolation, paired TLS-request permissions and revocation, DST gap/fold handling, persisted UTC/local-time metadata, concurrent claims/edits, delivery recovery, stale-ack rejection, bounded claim/list pagination, no-model natural/explicit commands and tool store access. An initial test used a nonexistent commitment-completion endpoint; repaired the test to the existing PUT/action=complete route. Existing tests/functions preserved.

## Real HTTP/process qualification

```bash
.venv/bin/python scripts/qualify_reminders.py --output docs/verification/backend_29/http_qualification.json
```

Exit 0, authorized temporary loopback servers. The qualifier restarts a disposable actual Flask backend repeatedly with synthetic account data. It controls time only inside its test child code, with no production clock override. Creates through authenticated chat, checks UTC conversion and no premature delivery, restarts before due work, restarts after lease claim, reclaims with stable delivery ID/new token, rejects stale ack, accepts duplicate matching ack and confirms no repeat after another restart. Only sanitized booleans saved; raw credentials/data stayed in automatically removed temporary directories. No physical phone notification or real-time Android scheduling claim.

## Other checks

```bash
.venv/bin/python -m py_compile reminders.py reminders_api.py reminders_chat.py tools/manage_reminders.py scripts/qualify_reminders.py app.py auth.py
.venv/bin/python scripts/qualify_reminders.py --help
git diff --check
python3 scripts/check_history_append_only.py bbe8dd6522a28001f14bea4699e929a71b8151d5
```

Compilation, help and whitespace exit 0. History checked immediately before checkpoint. Targeted changed/new source and evidence checked for credential/private-key patterns without printing values. Native delivery, Android timezone packaging, recurrence/snooze and reminder replica synchronization remain deferred. No model downloads, app design changes, daemon/autostart, external-service use or production data mutations.

## Final chat-routing refinement

After narrowing natural reminder interception to scheduling words (preserving ordinary memory-recall questions), ran with a fresh DATA_DIR and PYTHONPATH=.:

```bash
.venv/bin/python -m pytest -q tests/test_reminders_api.py > docs/verification/backend_29/final_chat_results.txt 2>&1
```

Exit 0: 15 passed, including ordinary “Remind me what my favorite color is” passing through normal chat. Compilation and targeted credential checks passed afterward.
