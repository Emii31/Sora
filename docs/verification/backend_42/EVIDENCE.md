# Phase 42 verification — 2026-12-02

Baseline 5bf4c942251da925d8c68920c58c05b6db7cc2c7. Backups/raw build/device logs: /mnt/data/Companion/recovery/backend_42. No production source changed.

## Focused regression

```sh
PYTHONPATH=. .venv/bin/python -m pytest tests/test_native_memory_sync_qualification.py tests/test_android_memory_sync.py tests/test_replica_enrollment.py tests/test_replica_transport.py -q
```

Exit 0; 50 passed in 8.09s (test_results.txt). Existing tests retained. Harness preflights refuse wrong/voice APKs, existing standard/test apps and an occupied phone backend before installing or mapping.

## Offline build

From miru-mobile/android with existing cached toolchain:

```sh
MIRU_BUILD_PYTHON=/mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk ./gradlew --offline --no-daemon --max-workers=2 -PsoraLive2d=false :app:assembleDebug :app:assembleDebugAndroidTest
```

Exit 0, 2m 9s. Production APK byte-identical to phase 41; only instrumentation changed. Unit suites were not needlessly rerun for unchanged production Java. Build hashes match physical evidence.

## Full native Motorola qualification

```sh
PYTHONPATH=. .venv/bin/python scripts/qualify_native_memory_sync.py --apk /mnt/data/Companion/recovery/backend_42/artifacts/app-native-sync.apk --test-apk /mnt/data/Companion/recovery/backend_42/artifacts/test-native-sync.apk --aapt /home/imam/Android/Sdk/build-tools/34.0.0/aapt --raw-logs /mnt/data/Companion/recovery/backend_42/device_logs --output docs/verification/backend_42/motorola_native_sync.json
```

Exit 0, ok:true. Four instrumentation methods each OK (1 test):

- initializeIndependentReplica starts the actual embedded backend via its callback, creates a synthetic local owner profile and exports only its replica ID to the host.
- enrollAndSynchronizeFourDatasets invokes the actual native PhoneMemorySync. Wrong fingerprint leaves no profile; correct fingerprint enrolls; Keystore-backed ready state and scoped TLS transfer work. Core/notes/archive/journals returned; archive and journal read through normal APIs; host independently observes phone core and seven merged notes. Token/profile changes, UI-thread execution and ungranted datasets are refused.
- resumeAndReconnectAfterProcessRestart verifies a distinct PID, resumes the real encrypted profile and explicitly sends one new synthetic note. Host observes eight notes and still one scoped server device, proving resume did not issue another credential.
- revokedPeerAndRemovedTrustRefused requires a real HTTP 401/403 after host revocation, then checks explicit removed-local-trust refusal and local profile deletion. No silent trust restoration or automatic enrollment. Notes remain intact.

TLS CA/certificate/peer/accounts are disposable. Fixture contains only invitation and public CA/origin/fingerprint, delivered via stdin into an app-private file with mode 600. No owner/scoped credentials in ADB arguments, logs or committed evidence. The native adapter stores peer credentials/pending state through Keystore as implemented in phase 41.

A uniquely allocated phone tcp:0 --no-rebind ADB reverse mapping connects phone loopback to the temporary laptop loopback TLS server. Removed only that mapping; earlier reverse mappings preserved. Both fresh test packages removed and approved voice APK fingerprint unchanged; no private voice data read. No Activity, real contacts, microphone, real memory or outgoing communication. No persistent listener/service/settings change.

## Limits and next test

USB-assisted pinned TLS is not Wi-Fi or cable-free qualification. Real network routing, disconnection while actively transferring, final UI/consent controls and installed daily-use packaging remain open. Existing per-page accepted changes are retained after failure; no whole-account rollback claim. Phase 43 will qualify direct private-LAN transport. Phase 39 screenshot protection limitation remains unchanged.
