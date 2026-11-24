# Phase 7.6 — Prepare phone drafts through laptop chat

The authenticated local laptop can prepare phone drafts through `POST /api/chat`. Send an exact `/phone` command in the request's `text` field.

| Command | Action |
| --- | --- |
| `/phone` | Show command help. |
| `/phone devices` | Show paired device names and IDs. |
| `/phone call DEVICE_ID NUMBER` | Prepare a call draft for the selected device. |
| `/phone sms DEVICE_ID NUMBER` | Prepare an SMS draft. Start the message on the next line. |

Commands reuse the draft API's owner authentication, validation, device targeting and expiry. They return a direct `phone_draft_command` response and stay outside model requests and ordinary chat history. Preparations can be retrieved using the Android pairing client. The chat response does not include the SMS body. The existing app still needs direct response rendering and a phone review screen. The backend performs no telephony action.

## Verification

- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_phone_drafts.py tests/test_notes_chat.py tests/test_device_pairing.py tests/test_private_pairing_listener.py tests/test_shared_memory_backend.py tests/test_chat_error_copy.py tests/test_chat_preflight_routing.py`. 41 passed, exit 0. The tests covered model bypass, rejection on the remote launcher, same-account phone isolation and ordinary chat routing.
- From `/mnt/data/Companion/recovery/phase_07_06`, ran `PYTHONPATH=/mnt/data/Companion/Miru /mnt/data/Companion/Miru/.venv/bin/python -B -u verify_draft_commands.py LAPTOP_WIFI_IP MOTOROLA_WIFI_IP` with the current addresses. Exit 0. The laptop listed the paired Motorola and prepared both drafts from chat. The Motorola retrieved the exact SMS body, dismissed one draft, and lost draft access after revocation. A phone-originated creation command was rejected. Used a disposable account and Android shell HTTPS client with no USB reverse forwarding. [Device evidence](../verification/phase_07_06/draft-commands-wifi.json)

## Handoff

The Phase 7 backend supports notes and review drafts for calls and SMS. App controls, broader device actions and system dialer/composer integration remain future work. While the app stage stays deferred, Phase 8 can begin with an inventory and design for owner-reviewed skill proposals.
