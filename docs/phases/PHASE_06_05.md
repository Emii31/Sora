# Phase 6.5 — Verify the laptop certificate during Android pairing

The native Android client now accepts the supplied CA file and a SHA-256 fingerprint obtained independently from the laptop. It limits the input file to 64 KiB, checks that the certificate is a currently valid X.509 CA, and compares its DER fingerprint before making a pairing request. On a match, the existing TLS chain and hostname checks still run before the code is sent. The verified native client can be called from a future Android document-picker flow on a background thread. The caller closes the input stream and supplies the fingerprint and one-time code separately.

On the laptop, display the SHA-256 fingerprint of the public CA certificate with:

```sh
openssl x509 -in path/to/local-ca.pem -noout -sha256 -fingerprint
```

Use the value after `=` from the trusted laptop display. The certificate file can be transferred separately. Compare the fingerprint of the CA certificate used to issue the HTTPS server certificate. Keep the CA private key on the laptop. Fingerprint comparison authenticates the file only when the expected fingerprint comes from an independently trusted source.

## Verification

- Compiled the production Java classes into a disposable debug APK using `bash build_probe.sh` from `/mnt/data/Companion/recovery/phase_06_05`, exit 0.
- Ran `PYTHONPATH=/mnt/data/Companion/Miru /mnt/data/Companion/Miru/.venv/bin/python -B -u verify_phone.py LAPTOP_WIFI_IP MOTOROLA_WIFI_IP` from the same directory with the current private addresses, exit 0. The Motorola rejected a different valid CA, an invalid fingerprint and an oversized certificate file. The device list remained empty, and the same code subsequently worked with the correct certificate and laptop fingerprint. A later rejected import preserved the paired profile. Restart, shared note read/write, TLS certificate renewal, hostname checking and revocation all passed again. The disposable APK was removed and no USB forwarding was used. [Physical test evidence](../verification/phase_06_05/android-trust-import.json)
- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_device_pairing.py tests/test_private_pairing_listener.py tests/test_shared_memory_backend.py tests/test_mobile_notification_memory_ui.py tests/test_owner_ai_config.py` from the repository, exit 0 with 29 passed.

Ordinary Android app integration, including the file picker and fingerprint entry, is deferred to the app stage. The existing Android app was untouched. No full Capacitor APK was built.
