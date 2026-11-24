# Phase 8.6 — Laptop skill management CLI

Run the CLI from the Sora checkout while the local backend is running for the laptop owner's account. It reads the existing launcher config and connects only to `127.0.0.1`. It neither follows redirects nor uses proxy settings. The default backend port is 5000. Put `--port PORT` or `--config PATH_TO_CONFIG_JSON` before the subcommand to choose a different local port or launcher config.

## Propose, review and run a checklist

```sh
.venv/bin/python -m scripts.manage_skills propose packing --name "Packing checklist" --description "Format a packing list" --heading "Packing"
.venv/bin/python -m scripts.manage_skills list
.venv/bin/python -m scripts.manage_skills review packing 1
.venv/bin/python -m scripts.manage_skills approve packing 1 REVIEWED_DIGEST --confirm
printf '%s\n' Passport Charger | .venv/bin/python -m scripts.manage_skills run packing 1 REVIEWED_DIGEST
```

Use the version returned by `propose` and replace `REVIEWED_DIGEST` with the full digest from `review`. The example assumes this is the first version. The `run` command reads supplied text from standard input and writes only Markdown to standard output. Other successful commands display JSON. To view additional proposals, pass the returned `next_offset` to `list --offset`.

## Disable or restore

```sh
.venv/bin/python -m scripts.manage_skills status packing
.venv/bin/python -m scripts.manage_skills disable packing --revision CURRENT_REVISION --confirm
.venv/bin/python -m scripts.manage_skills status packing
.venv/bin/python -m scripts.manage_skills restore packing 1 REVIEWED_DIGEST --revision CURRENT_REVISION --confirm
```

Replace `CURRENT_REVISION` with the revision in the immediately preceding status response. Skills with no control history start at revision 0. Restoration selects the exact approved version and digest. The CLI leaves the launcher config intact and uses the existing proposals API. The app has no skills interface in this phase.

## Verification

- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_manage_skills.py tests/test_manage_private_pairing.py tests/test_skill_proposals.py tests/test_agent_modes_attention.py tests/test_chat_preflight_routing.py tests/test_notes_chat.py tests/test_phone_drafts.py tests/test_private_pairing_listener.py`. 73 passed, exit 0.
- From `/mnt/data/Companion/recovery/phase_08_06`, ran `PYTHONPATH=/mnt/data/Companion/Miru /mnt/data/Companion/Miru/.venv/bin/python -B verify_skills_cli.py`, exit 0. The harness ran the CLI as separate processes against a disposable loopback backend. It verified proposal submission, listing, review, explicit approval, Unicode Markdown output, disablement across restart and restoration. The alternate version stayed blocked after restoration. The launcher config was unchanged and the CLI output contained no account credential.

## Handoff

Add a synthetic preview for the exact pending proposal so the owner can see its output before deciding whether to approve it.
