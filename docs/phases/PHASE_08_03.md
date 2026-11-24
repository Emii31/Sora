# Phase 8.3 — Owner approval of an exact skill proposal

The authenticated laptop owner can approve a previously reviewed version with `POST /api/skill-proposals/<skill_id>/<version>/approve`. Send the digest returned by reading that version and set `confirm` to the JSON boolean `true`.

```json
{"digest": "COPY_THE_REVIEWED_PROPOSAL_DIGEST_HERE", "confirm": true}
```

The backend compares the request with the stored digest and recomputes the hash of the saved canonical payload. A digest mismatch returns 409, an unknown version returns 404 and an invalid confirmation returns 400. A successful response returns the proposal with `status: "approved"` and an `approved_at` timestamp.

Approvals live in a separate table in the owner's existing `skill_proposals.sqlite3` database. Each record contains the skill ID, version, digest and approval time. An identical retry returns the original decision. Concurrent confirmations yield one record. The original proposal row remains immutable. New revisions require their own approval, and all read routes report the status of the exact version. Access remains through the explicit local-account bearer header on laptop loopback.

Approval records owner consent. Active version selection, invocation, disablement and rollback are future work. This phase adds no callable skill or install path.

## Verification

- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_skill_proposals.py tests/test_agent_modes_attention.py tests/test_chat_preflight_routing.py tests/test_notes_chat.py tests/test_phone_drafts.py tests/test_private_pairing_listener.py`. 65 passed, exit 0. Tests covered exact digest matching, explicit confirmation, paired-phone and guest-account denial, concurrent retries and an existing proposal database.
- From `/mnt/data/Companion/recovery/phase_08_03`, ran `PYTHONPATH=/mnt/data/Companion/Miru /mnt/data/Companion/Miru/.venv/bin/python -B verify_approval.py`, exit 0. The disposable loopback backend approved one version, rejected its digest for a different version, and retained the original decision across a process restart. The later version stayed pending and a run request returned 404.

## Handoff

Implement explicit owner invocation of the checklist formatter, gated on the previously approved version and digest. Verify activation and invocation without importing proposal data into the Python registry.
