# Phase 7.1 — Personal notes backend

The authenticated notes API gives the laptop and its paired phone access to personal notes in one account. Notes live in `personal_notes.sqlite3` in that account's data directory. The laptop backend is the source of truth. Create, list and read require an account bearer header. A paired phone requests the three operations through the existing private HTTPS listener and loses access on revocation. Note bodies are kept out of general memory prompts and list responses.

| Method | Route | Result |
| --- | --- | --- |
| POST | `/api/notes` | Create a note from JSON with `title` and `content`. Returns 201 and the note. |
| GET | `/api/notes?offset=0` | Return up to 50 note summaries, newest first, and `next_offset`. |
| GET | `/api/notes/<uuid>` | Return one note from the current account. |

The title accepts 1 to 120 printable characters. The API accepts up to 10,000 Unicode characters of content and preserves the original line breaks. Responses are marked no-store. Existing clear-all and account deletion remove account data including notes.

## Verification

- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_notes_api.py tests/test_device_pairing.py tests/test_private_pairing_listener.py tests/test_shared_memory_backend.py tests/test_auth_delete.py tests/test_manage_private_pairing.py`. 46 passed, exit 0. The initial run exposed an overly strict cache-header assertion. The final assertion checks the no-store directive alongside the existing global cache directives.
- From `/mnt/data/Companion/recovery/phase_07_01`, ran `PYTHONPATH=/mnt/data/Companion/Miru /mnt/data/Companion/Miru/.venv/bin/python -B -u verify_notes.py LAPTOP_WIFI_IP MOTOROLA_WIFI_IP` with the two current private addresses. Exit 0. The Motorola made scoped HTTPS requests with its Android shell network client while USB issued commands. Both devices created and read each other's notes over the disposable account. A note retained its exact Unicode content and line breaks across a backend restart. Revocation denied the phone, and the laptop could still read the note. Temporary device files and listeners were cleaned up. [Device evidence](../verification/phase_07_01/notes-wifi.json)

## Handoff

The app and conversational control were deferred. The next notes slice can add explicit edit and delete operations, then expose notes through the app or deliberate conversation commands. Phone calls and SMS are separate features.
