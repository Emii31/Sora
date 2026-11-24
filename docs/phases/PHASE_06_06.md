# Phase 6.6 — Manage private pairing from the laptop

The laptop command issues one-time pairing codes, shows paired phones with their device IDs, and revokes one phone at a time. It reads the existing local launcher config, sends its owner credential only to the owner listener at `127.0.0.1`, and does not follow redirects or use HTTP proxies. It uses the existing pairing API and has no direct access to the pairing database. Issuing a new code replaces any unused code for the account. A code expires in five minutes.

## Run from the Sora repository

Start the opt-in [private pairing listener](PHASE_06_03.md) with the laptop's existing Sora account data. The commands use the normal desktop launcher config and owner port 5000 by default. To choose another local config or owner port, put `--config PATH_TO_CONFIG_JSON` and `--port PORT` before the subcommand.

```sh
.venv/bin/python -m scripts.manage_private_pairing issue
.venv/bin/python -m scripts.manage_private_pairing list
.venv/bin/python -m scripts.manage_private_pairing revoke DEVICE_ID
```

Enter the code on the pairing client before it expires. The laptop's reusable owner credential stays in the existing launcher config. The ordinary Android app's pairing screen remains deferred.

## Verification

- `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_manage_private_pairing.py tests/test_device_pairing.py tests/test_private_pairing_listener.py tests/test_shared_memory_backend.py tests/test_local_single_device_mode.py tests/test_mobile_notification_memory_ui.py tests/test_owner_ai_config.py` completed with 57 passed, exit 0.
- From `/mnt/data/Companion/recovery/phase_06_06`, ran `PYTHONPATH=/mnt/data/Companion/Miru /mnt/data/Companion/Miru/.venv/bin/python -B -u verify_phone.py LAPTOP_WIFI_IP MOTOROLA_WIFI_IP` with the current private addresses, exit 0. The command issued a real code and listed the physical Motorola after the disposable Android client paired over Wi-Fi. After revocation, the client received HTTP 401 and cleared its encrypted profile. The laptop owner credential still worked and the launcher config bytes were identical. A remote URL in the test config and an HTTP proxy in the environment did not redirect the commands. The test APK was removed. [Device evidence](../verification/phase_06_06/pairing-management.json)

## Handoff

The pairing backend and laptop owner commands are ready for the Android app stage. Future app work can use the Phase 6.5 native certificate import and this command to issue grants during integration tests. The phone test used the Phase 6.5 debug package and a disposable laptop account.
