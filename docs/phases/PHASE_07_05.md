# Phase 7.5 — Native Android draft retrieval and dismissal

The existing `PrivatePairingClient` reads typed call and SMS drafts through the saved HTTPS origin and encrypted pairing profile. Each draft exposes its ID, recipient, kind, optional SMS text and expiry in Unix seconds. Dismissal checks the ID locally and accepts the endpoint's empty HTTP 204 response. An authenticated HTTP 401 clears the saved profile. A 404 for an absent or expired draft preserves pairing.

The native methods are ready for a future review screen to call on a background thread. This phase adds retrieval and dismissal only. No production screen, dialer action, SMS composer, or messaging permission was added.

## Verification

- From `/mnt/data/Companion/recovery/phase_07_05`, ran `bash build_probe.sh`, exit 0. The disposable APK compiled the production pairing classes as written. APK SHA-256 `2409c67ed52d97a8a80eb688ac8f58137b41d961e9273f1661678f7a4f64b98e`.
- From the same directory, ran `PYTHONPATH=/mnt/data/Companion/Miru /mnt/data/Companion/Miru/.venv/bin/python -B -u verify_phone.py LAPTOP_WIFI_IP MOTOROLA_WIFI_IP` with the current private addresses, exit 0. The native client on the Motorola retrieved both draft types and preserved Unicode and line breaks in the SMS text. It rejected a path-like draft ID before contacting the server, dismissed the call draft, and retained the other draft after a repeat dismissal returned 404. Revocation returned 401 on a draft request and cleared the profile. Pairing, memory read and write, TLS trust and restart checks passed again. The trial used a disposable account and separate debug APK over private Wi-Fi. No calls or SMS were initiated. [Device evidence](../verification/phase_07_05/native-drafts-wifi.json)
- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_phone_drafts.py tests/test_device_pairing.py tests/test_private_pairing_listener.py tests/test_shared_memory_backend.py tests/test_notes_chat.py tests/test_manage_private_pairing.py tests/test_mobile_notification_memory_ui.py`. 39 passed, exit 0.

## Handoff

The phone draft backend and native transport are ready for a future review screen. The next backend slice can add explicit laptop-side chat commands to prepare drafts, while phone-side review remains app work.
