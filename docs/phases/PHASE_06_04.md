# Phase 6.4 — Persistent Android trust and protected phone credentials

Added a native client for the scoped private pairing API. Pairing takes a local CA certificate obtained through a trusted channel, a direct HTTPS origin and a single-use code. Requests validate the certificate chain and hostname with a trust store containing only that CA. The client rejects redirects and uses the saved origin for subsequent requests. It does not add a CA to Android's system trust store.

The profile contains the origin, local CA, device ID, account ID and scoped phone bearer credential. It uses AES-GCM with an Android Keystore key and an atomic file in Android's no-backup directory. A new process can reload it without the original pairing code or CA import file. A TLS error preserves the saved profile. A successful authenticated channel returning HTTP 401 clears it. [Android Keystore](https://developer.android.com/privacy-and-security/keystore), [Android TLS validation](https://developer.android.com/privacy-and-security/security-ssl)

## Motorola verification

Compiled the same two production Java classes into a separate debug APK and ran the test against a disposable laptop account over the Phase 6.3 private HTTPS listener. The APK set backup and cleartext traffic to disabled and was uninstalled at the end.

- Paired, wrote a shared note and checked on the phone that the Keystore key was non-exportable. The profile file was in the no-backup directory and had no plaintext credential or CA fields.
- Force-stopped the probe and launched it in a new process. The new process recovered the exact note from the laptop without the original CA import file.
- A server with a replacement CA was rejected. A server certificate for the wrong hostname signed by the original CA was also rejected. Neither failure discarded the profile.
- A renewed certificate signed by the original CA restored access using the saved profile. The laptop read the same note.
- The owner revoked the phone. Android received HTTP 401 and removed the saved profile. A further process start confirmed it was absent and the laptop owner credential still worked.

The regular Android app still needs an entry point for trust import and native pairing. This phase verified the native components in a separate package. The full Capacitor APK was not built, and its local Capacitor Android package was absent in this workspace.

## Reproduction and results

- From `/mnt/data/Companion/recovery/phase_06_04`, ran `bash build_probe.sh`, exit 0. The final APK SHA-256 was `dbdde0189fb0664b623fa3cda15839eb04b69594e80c85499391dcd784fc1469`.
- Ran `PYTHONPATH=/mnt/data/Companion/Miru /mnt/data/Companion/Miru/.venv/bin/python -B verify_phone.py LAPTOP_WIFI_IP MOTOROLA_WIFI_IP`, exit 0 on the final run. The initial expanded run hit the previous port's TCP TIME-WAIT state. Retried on a free port in the existing allow range. Verified the probe package was removed, the test listener was stopped, and there was no USB reverse forwarding. [Android test evidence](../verification/phase_06_04/android-pairing-profile.json)
- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_device_pairing.py tests/test_private_pairing_listener.py tests/test_shared_memory_backend.py tests/test_mobile_notification_memory_ui.py tests/test_owner_ai_config.py`. 29 passed, exit 0.
