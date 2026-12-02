# Phase 41 evidence — 2026-12-02

Starting checkpoint ef260c2ecc43becb071bf372e1fbacf586fe7f7c. Pre-edit backups, build logs and raw synthetic device output: /mnt/data/Companion/recovery/backend_41. No credentials, real memories or runtime account dumps committed.

## Python/API/protocol regression

```sh
PYTHONPATH=. .venv/bin/python -m pytest tests/test_android_memory_sync.py tests/test_android_sync_store_qualification.py tests/test_replica_enrollment.py tests/test_replica_enrollment_api.py tests/test_replica_transport.py tests/test_replica_transport_api.py tests/test_sync_control.py -q
```

Exit 0, 100 passed in 9.21s (test_results.txt). Verifies pending-before-trust state, same-credential resume, fingerprint/origin/account/expiry/grant refusal, existing-profile preservation, removed trust refusal before remote request, explicit subset/one attempt, local-only forget, and safe qualifier preflights. Existing test functions preserved. Native state is mocked for these tests; they do not prove encryption.

## Real TLS enrollment and transfer

```sh
PYTHONPATH=. .venv/bin/python scripts/qualify_android_memory_sync.py --output docs/verification/backend_41/tls_bridge.json
```

Exit 0, ok:true. Separate temporary account/backend processes with generated CA and verified loopback TLS. Fingerprint mismatch refuses redemption; synthetic interruption after redemption keeps pending state; a recreated memory bridge resumes the same credential without another redemption; all four datasets transfer; remote revocation refuses another sync. No production data or physical phone used. This bridge stores state in memory for protocol qualification; no Android encryption claim. A first qualifier attempt used device_id instead of the device list's id and failed before its revocation assertion; corrected and rerun from clean disposable state. No passing evidence from that failed attempt is substituted for the final result.

## Offline Android build and units

From miru-mobile/android, existing cached toolchain:

```sh
MIRU_BUILD_PYTHON=/mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk ./gradlew --offline --no-daemon --max-workers=2 -PsoraLive2d=false :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest
```

Initial compile/units exit 0 in 2m 10s. Full APK/units build exit 0 in 2m 39s; 23 unit tests, zero failures/errors/skips. A final local-trust refinement required repackaging with :app:assembleDebug :app:assembleDebugAndroidTest under the same environment; exit 0 in 2m 21s. Final generated Python includes that refinement. APK hashes and unit suites in build_results.json match motorola_keystore.json. No permissions, services, activities or WebView interface added. Original PrivatePairingStore constructor still uses its original key alias and filename.

## Physical Motorola encrypted-store and callback checks

```sh
PYTHONPATH=. .venv/bin/python scripts/qualify_android_sync_store.py --apk /mnt/data/Companion/recovery/backend_41/artifacts/app-sync-store.apk --test-apk /mnt/data/Companion/recovery/backend_41/artifacts/test-sync-store.apk --aapt /home/imam/Android/Sdk/build-tools/34.0.0/aapt --raw-logs /mnt/data/Companion/recovery/backend_41/device_logs --output docs/verification/backend_41/motorola_keystore.json
```

Exit 0; each instrumentation method returned OK (1 test):

- encryptedStoreIntegrityAndAccountSeparation: synthetic token/CA absent from encrypted no-backup bytes, exact decrypt round-trip, non-exportable Keystore key, tampered ciphertext refused, copied ciphertext fails under another account key.
- encryptedPendingStateSurvivesProcessRestart: verified distinct PID after force-stop, exact encrypted pending state loaded, explicit clear removes profile.
- pythonAdapterLoadsAndCallsNativeBridge: packaged Android Python imports android_memory_sync, calls a synthetic Java bridge and returns valid JSON summary without private payload.

Fresh disposable standard/test packages only; harness refuses existing packages or wrong/voice APK. No foreground Activity, microphone, contacts, real memory transfer or approved voice private-data access. Test packages removed and approved voice APK fingerprint unchanged. No ADB forwarding/reversing or device setting changes. Non-exportability does not establish StrongBox/hardware backing.

## Remaining boundary

These checks qualify protocol, encrypted storage and callback packaging separately. They do not exercise PhoneMemorySync's complete native account-authenticated enrollment/synchronization against a remote peer on the phone; phase 42 must do that. No daily-use app deployment, UI enrollment/consent interface, automatic reconnect, whole-account atomic rollback, remote revocation on local profile deletion or screenshot protection claim. Enrollment credentials lost before encrypted save require owner-side credential/invitation review. Already accepted memory pages remain after later cancellation/failure. Approved voice and final visual app design unchanged.
