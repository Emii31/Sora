# Phase 43 evidence — 2026-12-02

Baseline 93537e147ef200d20c32db67277b60d2fb14fefe. Recovery originals/raw logs: /mnt/data/Companion/recovery/backend_43.

## Tests and source scope

```sh
PYTHONPATH=. .venv/bin/python -m pytest tests/test_private_lan_sync_qualification.py tests/test_native_memory_sync_qualification.py tests/test_android_memory_sync.py tests/test_replica_transport.py -q
```

Exit 0; 52 passed in 6.35s. Tests reject wildcard/public/link-local/named listener addresses, invalid ports and incomplete endpoint selection before files/device work. Existing loopback defaults remain. Only disposable harness code changed; production APK/test APK reused from phase 42 without rebuilding. Their hashes match motorola_wifi_sync.json.

## Physical direct-Wi-Fi qualification

```sh
PYTHONPATH=. .venv/bin/python scripts/qualify_native_memory_sync.py --apk /mnt/data/Companion/recovery/backend_42/artifacts/app-native-sync.apk --test-apk /mnt/data/Companion/recovery/backend_42/artifacts/test-native-sync.apk --aapt /home/imam/Android/Sdk/build-tools/34.0.0/aapt --raw-logs /mnt/data/Companion/recovery/backend_43/device_logs_allowed --output docs/verification/backend_43/motorola_wifi_sync.json --lan-host LAPTOP_PRIVATE_IP --phone-wifi MOTOROLA_PRIVATE_IP --lan-port 19443
```

Use current wlan0 RFC1918 addresses; the exact session addresses were read from each interface and supplied to the reviewed tool call, rather than persisted as a permanent app setting. Peer TLS binds only that specific laptop address; generated CA certificate has matching IP SAN. Owner API remains loopback. No wildcard/public bind or certificate/hostname bypass.

Exit 0. Four real native device methods each OK (1 test), covering independent replica, native enrollment, all four datasets with read-back, session/profile/UI-thread/subset refusal, encrypted restart/reconnect, revoked credential/removed trust and explicit local-only forget. Host independently checked core and merged notes; transfer access-log source matched the phone Wi-Fi address. No ADB reverse created; prior mappings preserved. No foreground Activity, real memory or approved voice private data. Test apps/server removed; voice APK unchanged. USB was attached for test control, not data; no fully unplugged claim.

## Failed attempts and firewall cleanup

First attempt lost USB before fixture/enrollment; server stopped. After owner reconnection, test marker and exact APK hashes established ownership before removing orphaned test apps. Second attempt timed out in TCP connect, before TLS handshake. Both endpoints route via wlan0. Credential-free TCP probe worked locally but not from phone; UFW active/default INPUT DROP. No TLS checks weakened.

Owner approved a temporary wlan0/TCP 19443 rule restricted to the phone and laptop private addresses. sudo -n could not elevate because this execution environment sets no_new_privileges; no bypass attempted. Owner ran the exact narrow allow command in their terminal and confirmed Done. Qualification then passed. Owner ran the exact matching delete command and confirmed Removed. A subsequent credential-free probe again worked locally and was blocked from the phone. See network_probe.json, attempts.json and firewall_cleanup.json; privileged firewall rules were not independently read, so cleanup is owner-confirmed plus network-observed, not a root ruleset audit. No automatic-review rejection occurred.

## Limits

No permanent server/firewall setup, final consent UI or daily-use app deployment. Physically unplugged/lifecycle/Doze operation is separate. Screenshot protection remains unverified as recorded in phase 39. No real user memory transfer or approved voice changes.
