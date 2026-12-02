# Phase 39 verification — 2026-12-02

Baseline: 1c23a1f6ce685daa7eb0f154c066a118b88c22ad. Recovery originals and raw device/build logs: /mnt/data/Companion/recovery/backend_39/. No credentials, real contacts or private voice data are included here.

## Source and regression checks

Earlier selected backend/frontend run: 97 passed (test_results.txt). Final selected run: 74 passed, exit 0 (final_test_results.txt):

```sh
PYTHONPATH=. .venv/bin/python -m pytest tests/test_contact_selection_frontend.py tests/test_android_contact_selection_qualification.py tests/test_local_contacts.py tests/test_local_contacts_api.py tests/test_local_phone_actions.py tests/test_local_phone_actions_api.py tests/test_android_phone_action_qualification.py tests/test_owner_ai_config_frontend.py -q
```

The frontend test executes the actual sendCompanionMessage function in Node: exact /contacts add invokes native selection without model/network/history writes; unsupported/native-error feedback is generic; other input follows the original path. Existing inline-script parser remains mandatory. API access probe checks owner authentication and returns no contact records. Harness tests refuse an existing normal/test/voice package or an occupied embedded port before installing.

## Cached Android builds

Run from miru-mobile/android with the existing cached SDK/toolchain, no global installs:

```sh
MIRU_BUILD_PYTHON=/mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk ./gradlew --offline --no-daemon --max-workers=2 -PsoraLive2d=false :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest
```

Corrected full build exit 0 in 2m 12s; 21 Android unit tests, zero failures/errors/skips. Final instrumentation-only rebuild used the same environment and :app:assembleDebugAndroidTest, exit 0 in 2m 4s. Production APK unchanged between corrected full and final test-only builds. Hashes and test counts in build_results.json. Production APK has no READ_CONTACTS/WRITE_CONTACTS/CALL_PHONE/SEND_SMS and no synthetic provider; provider is in test APK only. Final test APK hash matches motorola_contact_selection.json.

Template changed only within sendCompanionMessage for explicit native dispatch: 12,823 to 12,836 lines (13 added functional lines), original styles and IDs preserved. No translation-only fixed-line-count claim applies to this functional addition.

## Physical Motorola qualification

Owner answered Ready now for a brief foreground test with synthetic contacts and intercepted picker/dialer. Command, run from project root:

```sh
PYTHONPATH=. .venv/bin/python scripts/qualify_android_contact_selection.py --apk /mnt/data/Companion/recovery/backend_39/artifacts_fixed/app-selected-contact.apk --test-apk /mnt/data/Companion/recovery/backend_39/artifacts_functional/test-selected-contact.apk --aapt /home/imam/Android/Sdk/build-tools/34.0.0/aapt --raw-logs /mnt/data/Companion/recovery/backend_39/device_logs_functional --output docs/verification/backend_39/motorola_contact_selection.json
```

Exit 0 for the required functional qualification; selectedFixtureImportAndNamedReview and selectedContactAndNamedReceiptSurviveRestart each returned OK (1 test). Checks: no row read on cancel/malformed/profile change; denied/multirow refusal; one synthetic row; no save before explicit review; exact name/number in native review; intercepted ACTION_DIAL; saved contact/labelled released receipt survive force-stop restart; released request cannot reopen. Real provider/picker/dialer were not used. No call/text sent. Test packages removed; approved voice APK fingerprint unchanged; its private data not accessed; no ADB forward/reverse created.

## Retained failing diagnostic and earlier attempts

secureWindowFlagDiagnostic remains a strict test and failed with secure_window_flag_unavailable. Both actual form/review flags were false in final device evidence. Overall ok:true denotes required contact/phone functional checks, not a passing security diagnostic. Four earlier functional attempts stopped before Save on this extra assertion (original Activity check, actual dialog check, UI-thread read, and direct addFlags/setFlags probe). Raw evidence remains in device_logs, device_logs_fixed, device_logs_ui_flags and device_logs_flags_probe; sanitized first summary in initial_device_failure.json. The direct probe observed 25165826 before and after both setters; FLAG_SECURE is 8192. Production bytecode requests the flag before/after showing dialogs. No cause is established; no phone protection setting was changed. We separated this architect-added extra diagnostic from consent/owner/row/save gates; none of those mandatory gates was relaxed. Screenshot/recording protection is NOT established on this phone.

Real Android contact-provider URI grants and manufacturer picker rendering are pending. Final daily-use app/voice packaging remains deferred; no new voice tuning or final design was performed. No live call/SMS transport is claimed.
