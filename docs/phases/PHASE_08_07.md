# Phase 8.7 — Preview a skill and set the phone-first direction

The authenticated owner can preview the exact proposal version through `GET /api/skill-proposals/<skill_id>/<version>/preview` or the current laptop CLI:

```sh
.venv/bin/python -m scripts.manage_skills preview packing 1
```

The response includes the version, digest, current approval status, fixed sample text and the resulting Markdown. The preview verifies the saved payload digest and uses only the built-in checklist formatter. Previewing leaves approval and control state unchanged. A pending version still cannot run with user-supplied input.

## Phone-first target

The Motorola is Sora's primary device. The target is daily chat and voice, notes, long-term memory, and owner-reviewed skills on the phone with the laptop backend stopped. Phone and SMS actions should be reviewed on the phone. The laptop is an optional companion for development, backup, and heavier work when connected. Offline operation and voice latency need separate verification on the actual phone.

The current Phase 6 pairing path still uses laptop-hosted account data. The current skills API and CLI are verified on laptop loopback. The repository also has an embedded Android Python runtime with its own app-private data directory. The phone-first target does not move the existing laptop account or expand paired-phone access to the laptop's approval endpoints. Phone-native review will need the authority of the local phone owner.

The next milestone is to run a disposable account on the Motorola's embedded backend and verify that a note can be created, read after an app process restart, and accessed without reaching the laptop backend. Verify actual on-device storage before planning the migration of existing data. Keep laptop data intact during the transition.

## Verification

- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_manage_skills.py tests/test_manage_private_pairing.py tests/test_skill_proposals.py tests/test_agent_modes_attention.py tests/test_chat_preflight_routing.py tests/test_notes_chat.py tests/test_phone_drafts.py tests/test_private_pairing_listener.py`. 75 passed, exit 0.
- From `/mnt/data/Companion/recovery/phase_08_07`, ran `PYTHONPATH=/mnt/data/Companion/Miru /mnt/data/Companion/Miru/.venv/bin/python -B verify_skill_preview.py`, exit 0. The disposable loopback workflow verified CLI previews for two exact pending versions, rejected their normal runs before approval, and confirmed the existing approval and restoration flow still worked. No Android runtime or storage migration was tested in this phase.
