# Phase 7.3 — Explicit note commands through chat

The existing authenticated `POST /api/chat` route recognizes the exact `/note` command prefix. The laptop backend executes commands directly against the same account store as the Notes API. The paired phone uses the existing private HTTPS listener and scoped credential. Ordinary conversation continues through the existing chat process.

| Command | Action |
| --- | --- |
| `/note` | Show command help. |
| `/note add TITLE` | Add a note. Start its body on the next line. |
| `/note list [OFFSET]` | List notes, including their IDs. |
| `/note read ID` | Read the note and current revision. |
| `/note edit ID REVISION TITLE` | Replace the title and text. Start the new body on the next line. |
| `/note delete ID REVISION` | Delete the specified revision. |

Clients get a direct JSON response with `kind: "note_command"`, a `reply`, and structured note data where applicable. A stale edit or delete returns 409. Attachments and remote-launcher commands are rejected before forwarding. The command and result bypass the model and are omitted from general chat history. Clients must render the direct response to show it in the composer. Existing Android and desktop GUI rendering is deferred to app work.

## Verification

- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_notes_chat.py tests/test_notes_api.py tests/test_device_pairing.py tests/test_private_pairing_listener.py tests/test_shared_memory_backend.py tests/test_chat_error_copy.py tests/test_chat_preflight_routing.py`. 39 passed, exit 0.
- From `/mnt/data/Companion/recovery/phase_07_03`, ran `PYTHONPATH=/mnt/data/Companion/Miru /mnt/data/Companion/Miru/.venv/bin/python -B -u verify_notes_chat.py LAPTOP_WIFI_IP MOTOROLA_WIFI_IP` with the private addresses. Exit 0. The Motorola added a multiline Unicode note, read the laptop edit, and deleted the current revision. The stale deletion returned 409. The note did not enter chat history and phone revocation ended command access. The test used an Android shell HTTPS client, a disposable account and no USB reverse forwarding. [Device evidence](../verification/phase_07_03/note-commands-wifi.json)

## Handoff

The backend notes lifecycle and explicit commands are ready for app integration. The next device-task backend work can define how to prepare call and text drafts for confirmation on the paired phone.
