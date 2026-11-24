# Phase 8.5 — Disable a skill or restore an approved version

The authenticated laptop owner can read and update a skill's control state at `/api/skill-proposals/<skill_id>/control`. A GET returns the current mode and revision. A PUT requires explicit confirmation and the revision returned by GET.

Disable all versions of a skill with:

```json
{"mode": "disabled", "revision": 0, "confirm": true}
```

Select or restore an approved version with:

```json
{"mode": "selected", "revision": 1, "version": 1, "digest": "COPY_THE_APPROVED_PROPOSAL_DIGEST_HERE", "confirm": true}
```

Use the actual control revision in each request. A stale write that would change the current setting returns 409. Retrying the current selection or disablement returns the existing state. A pending version or mismatched digest cannot be selected. Disablement blocks new runs authorized after the change commits. A request already authorized may finish. Selection allows only the exact selected approved version and digest. The original proposals and approvals remain intact.

The control history is written as events in the existing per-account SQLite database. Skills with no control history retain Phase 8.4 behavior and can run explicitly named approved versions. Approving more versions does not alter an existing control selection or disablement.

## Verification

- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_skill_proposals.py tests/test_agent_modes_attention.py tests/test_chat_preflight_routing.py tests/test_notes_chat.py tests/test_phone_drafts.py tests/test_private_pairing_listener.py`. 67 passed, exit 0. Covered protected control updates, disablement, selection, stale writes, and approval history preservation.
- From `/mnt/data/Companion/recovery/phase_08_05`, ran `PYTHONPATH=/mnt/data/Companion/Miru /mnt/data/Companion/Miru/.venv/bin/python -B verify_skill_control.py`, exit 0. A disposable loopback backend preserved disablement and restoration across separate process starts. The restored formatter ran with the earlier heading. The newer approved version and a stale disable request were both rejected.

## Handoff

The owner workflow is available through the authenticated backend API. The next backend slice can provide a laptop CLI for proposal submission, review, approval, runs, disablement and restoration. The app interface remains deferred.
