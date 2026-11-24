# Phase 8.2 — Local skill proposal schema and storage

The laptop owner can submit and inspect pending checklist skill proposals through the loopback API with an explicit local-account bearer header. The authenticated owner's data directory contains `skill_proposals.sqlite3`. The file is created with mode `0600`. Proposals remain data and are separate from chat, model context and the Python tool registry.

| Method | Route | Result |
| --- | --- | --- |
| POST | `/api/skill-proposals` | Submit a proposal. A new immutable version returns 201. An identical normalized submission returns the existing version with 200. |
| GET | `/api/skill-proposals?offset=0` | List up to 50 proposals, newest first, with `next_offset`. |
| GET | `/api/skill-proposals/<skill_id>/<version>` | Read one version from the current account. |

Send the six fields below. Version 1 accepts the single capability `text.checklist`, lowercase skill IDs up to 48 characters, a name up to 80 characters, and a description up to 500 characters. The optional heading setting accepts up to 80 characters. The request body is capped at 8 KiB. Extra fields, capabilities, and settings outside the schema are rejected.

```json
{
  "schema_version": 1,
  "skill_id": "packing",
  "name": "Packing checklist",
  "description": "Format text supplied by the owner.",
  "capability": "text.checklist",
  "settings": {"heading": "Packing"}
}
```

The server normalizes display text and uses a SHA-256 digest over the canonical JSON. Changed data creates a new version. Retries of identical data return the matching version, including under concurrent submissions. Each version stays pending. Approval and execution are future work.

## Verification

- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_skill_proposals.py tests/test_agent_modes_attention.py tests/test_chat_preflight_routing.py tests/test_notes_chat.py tests/test_phone_drafts.py tests/test_private_pairing_listener.py`. 63 passed, exit 0. Covered schema bounds, immutable versions, duplicate retries, protected location, account scoping, paired-phone denial and the unchanged tool registry.
- From `/mnt/data/Companion/recovery/phase_08_02`, ran `PYTHONPATH=/mnt/data/Companion/Miru /mnt/data/Companion/Miru/.venv/bin/python -B verify_proposals.py`, exit 0. The disposable loopback backend served the same proposal after a process restart. A changed submission produced a new digest and version, and the initial version remained readable. No model or skill was executed.

## Handoff

Implement explicit owner approval of a specific version and digest, with a separate decision record. Skill invocation can follow after approval is verified.
