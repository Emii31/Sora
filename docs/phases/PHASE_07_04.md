# Phase 7.4 — Call and SMS review drafts

The local owner can prepare a call or SMS draft for one paired phone. Draft creation uses the authenticated laptop loopback listener. The phone retrieves and dismisses only drafts addressed to its credential through the existing private Wi-Fi HTTPS listener. The backend has no telephony action. Prompting the user and opening a native composer or dialer are app integration work.

| Method | Route | Result |
| --- | --- | --- |
| POST | `/api/phone-drafts` | Owner supplies `device_id`, `kind` (`call` or `sms`), `number`, and `message` for SMS. Returns 201 with `id` and `expires_at`. |
| GET | `/api/phone-drafts` | The paired phone retrieves the active drafts addressed to it. |
| DELETE | `/api/phone-drafts/<uuid>` | The paired phone dismisses one draft. Returns 204. |

The recipient accepts 3 to 15 digits with an optional leading plus and common visual separators. SMS draft text accepts up to 1,000 Unicode characters. Drafts expire after five minutes. The private pairing launcher keeps a maximum of 10 per phone and 200 total in memory, so restarting it drops pending drafts. Expired entries are discarded when the queue is next used. Revocation removes that phone's drafts. Drafts are excluded from chat history and disk storage.

## Verification

- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_phone_drafts.py tests/test_device_pairing.py tests/test_private_pairing_listener.py tests/test_shared_memory_backend.py tests/test_notes_chat.py tests/test_manage_private_pairing.py`. 27 passed, exit 0. Tests covered same-account phone isolation, expiry, capacity, malformed input, and revocation.
- From `/mnt/data/Companion/recovery/phase_07_04`, ran `PYTHONPATH=/mnt/data/Companion/Miru /mnt/data/Companion/Miru/.venv/bin/python -B -u verify_phone_drafts.py LAPTOP_WIFI_IP MOTOROLA_WIFI_IP` with the current private addresses, exit 0. The physical Motorola retrieved a call draft and an exact multiline Unicode SMS draft with an Android shell HTTPS client. It dismissed one draft independently. Restart cleared the queue and revocation rejected later access. The trial used a disposable account and synthetic recipient. No call or SMS was initiated. [Device evidence](../verification/phase_07_04/phone-drafts-wifi.json)

## Handoff

The next phase can connect the existing Android private pairing client to draft retrieval and dismissal. The full app still needs a review screen and an explicit user action before opening the relevant system app.
