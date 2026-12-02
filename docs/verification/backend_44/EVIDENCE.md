# Phase 44 verification — 2026-12-02

Baseline 3bf9389905829d05db77cdb49e04b1c40037709b. Backups/raw logs/frozen APKs: /mnt/data/Companion/recovery/backend_44.

## Source tests

```sh
PYTHONPATH=. .venv/bin/python -m pytest tests/test_memory_sync_controls.py tests/test_android_memory_sync.py tests/test_replica_enrollment.py tests/test_contact_selection_frontend.py tests/test_owner_ai_config_frontend.py tests/test_native_memory_sync_qualification.py tests/test_private_lan_sync_qualification.py -q
```

Exit 0, 63 passed (test_results.txt). Tests check local-only sanitized status/preview without peer calls, bad fingerprint/identity/fields/version refusal before state/redemption, private non-overwriting enrollment export with separate public fingerprint and actual Node dispatch of exact /memory sync without network/model/history. Existing test functions retained. Template differs from its backup only by the 13-line exact-command branch; original styles/IDs/other logic byte-identical.

## Android build

From miru-mobile/android:

```sh
MIRU_BUILD_PYTHON=/mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk ./gradlew --offline --no-daemon --max-workers=2 -PsoraLive2d=false :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest
```

Exit 0, 2m 37s; 23 Android unit tests with zero failures/errors. Final :app:assembleDebugAndroidTest invocation exit 0 in 1m 37s, all inputs current. Frozen DEX explicitly contains owner Activity/preview and positive enrollment/test-provider code. Artifact hashes in build_results.json. No new permission or service; non-exported Activity only. Synthetic memory-invite provider belongs only to androidTest manifest, never production APK.

## Physical owner-control test — incomplete and deferred

Prepared command:

```sh
PYTHONPATH=. .venv/bin/python scripts/qualify_native_memory_sync.py --apk /mnt/data/Companion/recovery/backend_44/artifacts/app-owner-sync.apk --test-apk /mnt/data/Companion/recovery/backend_44/artifacts_wait_fix/test-owner-sync.apk --aapt /home/imam/Android/Sdk/build-tools/34.0.0/aapt --raw-logs /mnt/data/Companion/recovery/backend_44/device_logs --output docs/verification/backend_44/motorola_owner_controls.json --controls-ui
```

This opens the disposable owner-controls Activity and therefore requires the owner's foreground readiness. No run/pass claimed yet. The real file picker is intercepted, synthetic test provider supplies one generated enrollment bundle, the wrong fingerprint must fail without state, explicit positive review must enroll, empty-default dataset selection/review/cancel/confirmed notes-only sync and forget cancellation are checked. Host access logs must show no unselected dataset transfer during UI sync. Existing native transfer/restart/revocation checks follow. The harness refuses existing normal/test apps, preserves the approved voice APK, removes only its allocated reverse mapping and temporary apps. Uses USB-assisted pinned TLS; no new UFW rule.

## Owner workflow (source implementation, daily-use packaging pending)

Exact /memory sync in the phone-local app opens controls; copy the public phone ID for the laptop's existing issue-replica command. Package that fresh private invitation with scripts/prepare_native_memory_invite.py --invite INVITE --origin PRIVATE_HTTPS_ORIGIN --ca-file CA_FILE --out FRESH_BUNDLE. The CLI prints the public CA fingerprint separately. Import one bundle and independently verify/enter that fingerprint, review origin/grants, then Connect. Enrollment alone does not synchronize. Pending state resumes with its saved credential. Ready state has no dataset checked by default; select, review, then Sync now. Forget removes only local connection state, not remote credentials/trust or memories.

The selected bundle is held in Activity memory only; no Python plaintext peer/CA/pending staging file. Closing during a transfer retains accepted pages; redemption before a successful encrypted save may require owner-side credential review. No whole-account rollback, screenshot protection, background sync, final design or daily-use installation claim. Approved voice unchanged.

## Actual attempts and deferral

Owner answered Ready now. Initial attempt passed independent account initialization and empty-view/picker-cancellation checks, then timed out waiting for retry after the wrong fingerprint. Its synchronization check could accept the progress dialog's hidden positive button. Tightened the test to visible Try again; instrumentation rebuild exit 0 in 1m 59s. The subsequent attempt was interrupted by USB reset; do not claim complete native owner-controls verification. Last ADB inventory showed the approved voice package only and no reverse mappings. No actual documents or real memories were used.

Owner now prioritizes standalone phone functionality and defers multi-device/Wi-Fi/desktop work. Implementation is preserved on deferred/memory-sync-controls, without promoting the new UI entry to active main. No further device or network work for this phase unless the owner later resumes it.
