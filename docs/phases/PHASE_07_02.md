# Phase 7.2 — Edit and delete personal notes

The laptop and an authorized paired phone can edit or delete a specific note. A single SQLite write checks the note ID and revision together. When another device changes the note first, the stale request receives 409 and the client can reload. The original database schema migrates in place and existing notes start at revision 1.

| Method | Route | Result |
| --- | --- | --- |
| GET | `/api/notes/<uuid>` | Read the note and its current `revision`. |
| PUT | `/api/notes/<uuid>` | Send JSON with `title`, `content` and the last-read integer `revision`. Returns 200 and the updated note with its new revision. |
| DELETE | `/api/notes/<uuid>?revision=2` | Supply the last-read revision. Returns 204 on success. |

A request with an invalid or missing revision returns 400. A note outside the caller's account or absent in that account returns 404. Existing create and list operations still work. Create and detail responses include the additive `revision` field. The title, content and original creation time of a migrated note are retained.

## Verification

- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_notes_api.py tests/test_device_pairing.py tests/test_private_pairing_listener.py tests/test_shared_memory_backend.py tests/test_auth_delete.py tests/test_manage_private_pairing.py`. 48 passed, exit 0. Tests exercised an original-schema note, concurrent edits, and account and revocation boundaries.
- From `/mnt/data/Companion/recovery/phase_07_02`, ran `PYTHONPATH=/mnt/data/Companion/Miru /mnt/data/Companion/Miru/.venv/bin/python -B -u verify_notes.py LAPTOP_WIFI_IP MOTOROLA_WIFI_IP` with the current private addresses. Exit 0. The Motorola's stale edit and delete returned 409. Its refreshed edit appeared on the laptop and survived a backend restart. After the Motorola deleted the current revision, the laptop received 404. Revocation blocked further Motorola mutations. The first run reached a valid 404 which the harness tried to parse as JSON. The rerun checked the status directly. [Device evidence](../verification/phase_07_02/notes-revisions-wifi.json)

## Handoff

The notes lifecycle is available through the backend API. App controls and explicit conversational note commands remain deferred. The next backend task can add deliberate note commands through the existing chat entry point with the account scope and revision checks intact.
