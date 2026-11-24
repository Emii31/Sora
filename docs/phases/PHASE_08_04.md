# Phase 8.4 — Run an approved checklist skill

The authenticated laptop owner can run the checklist formatter with `POST /api/skill-proposals/<skill_id>/<version>/run`. Supply the digest of the approved version and the text to format.

```json
{"digest": "COPY_THE_APPROVED_PROPOSAL_DIGEST_HERE", "text": "Passport\nTea"}
```

The request names one version explicitly. The server checks approval for that version and digest, then rechecks the saved payload digest before formatting. A missing version returns 404. A pending version or digest mismatch returns 409. Invalid input returns 400. A successful response contains the skill ID, version, digest, and Markdown output.

The built-in formatter turns each nonempty line into an unchecked item and uses the reviewed heading if present. It accepts up to 4,096 Unicode characters and 40 nonempty lines. The request body limit is 64 KiB to allow JSON-escaped Unicode. Formatting uses only the submitted text and reviewed setting. The API does not store input or output or route it to a model. The app has no skill interface in this phase.

## Verification

- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_skill_proposals.py tests/test_agent_modes_attention.py tests/test_chat_preflight_routing.py tests/test_notes_chat.py tests/test_phone_drafts.py tests/test_private_pairing_listener.py`. 66 passed, exit 0. The tests covered access boundaries, approval and version gating, altered payload rejection, Unicode and input bounds, and the absence of input from the proposal database and chat history.
- From `/mnt/data/Companion/recovery/phase_08_04`, ran `PYTHONPATH=/mnt/data/Companion/Miru /mnt/data/Companion/Miru/.venv/bin/python -B verify_checklist.py`, exit 0. A real disposable loopback server ran the approved version after restart, rejected the pending version, and returned the expected Unicode Markdown. Chat history stayed empty.

## Handoff

Add owner disablement and restoration of an earlier approved version. Until that control exists, an approved version can be invoked by name and digest through the authenticated loopback API.
