# Phase 45 evidence — 2026-12-03

Baseline 1d7cfafd5fcfdf9ca0e733788994283c861c96eb. Backups, logs, frozen APKs: /mnt/data/Companion/recovery/backend_45.

## Backend and qualifier

```sh
PYTHONPATH=. .venv/bin/python -m pytest tests/test_core_memory_edits.py tests/test_core_memory_limits.py tests/test_shared_memory_backend.py tests/test_local_phone_actions_api.py -q
PYTHONPATH=. .venv/bin/python -m pytest tests/test_phone_memory_qualification.py -q
```

Exit 0: 32 backend tests and 6 qualifier safety/control tests. Qualifier rejects wrong/voice APK, existing normal/test packages and busy backend before mutation; detached bounded test tolerates a control reconnect without re-running, propagates failures and refuses cleanup of a replaced APK. Initial regex escape warning corrected; final six-test run has no warnings.

## Offline Android build

From miru-mobile/android:

```sh
MIRU_BUILD_PYTHON=/mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk ./gradlew --offline --no-daemon --max-workers=2 -PsoraLive2d=false :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest
```

Exit 0 in 2m 7s. 26 unit tests, zero failures/errors/skips; Unicode codepoint/whitespace validation covered. Artifact hashes match motorola_memory_editor.json. No manifest permission/service added. CoreMemoryTestHostActivity is debug-only, non-exported, requires the standard disposable package, explicit intent flag and private test marker. Never a release/approved-voice launcher.

## Actual Motorola editor

```sh
PYTHONPATH=. .venv/bin/python scripts/qualify_phone_memory_editor.py --apk /mnt/data/Companion/recovery/backend_45/artifacts/app-memory-editor.apk --test-apk /mnt/data/Companion/recovery/backend_45/artifacts/test-memory-editor.apk --aapt /home/imam/Android/Sdk/build-tools/34.0.0/aapt --raw-logs /mnt/data/Companion/recovery/backend_45/device_logs --output docs/verification/backend_45/motorola_memory_editor.json
```

Exit 0; three instrumentation cases each OK (1 test). Uses actual SavedCompanionView memory hook, actual local owner/backend APIs and fresh synthetic account. Seeded nonempty chat/archive establish they survive clearing. Verified exact Unicode/whitespace edit, stale revision refusal and preserved draft, latest-review cancellation and explicit rebase/save, empty-save confirmation, clear cancellation, selected persona-only clearing, human/chat/archive untouched, and reload after distinct-process restart. A separately declared synthetic loopback HTTP-500 fixture verifies failed-save draft retention; switching back to the real account closes the private view. It is not a claim of physical disk-failure injection; existing backend tests cover atomic-write failure.

Detached am instrument is bounded; private shell log/control receipt in recovery records owned resources for cleanup and avoids coupling test completion to one USB shell. No ADB forward/reverse, Wi-Fi, peer server, voice/microphone/model run. Temporary APKs and shell logs removed. Approved voice APK fingerprint unchanged, no private voice data accessed. This did not update the installed daily voice app.

## Limits

Closing/backgrounding discards unsaved drafts; drafts survive conflict/error while the editor remains open, not process death. Already accepted writes cannot be rolled back on a later account switch. Clearing a core block does not delete chat/archive or prevent later learning. FLAG_SECURE is requested but phase 39's Motorola limitation remains; screenshot protection not claimed. Final design, daily-app promotion and voice verification remain separate. Phase 46 prepares same-package/signer promotion and private backup, with no uninstall/data clear.
