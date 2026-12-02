# Phase 46 verification

Build command: MIRU_BUILD_PYTHON=<isolated Python 3.12> JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk ./gradlew --offline --no-daemon --max-workers=2 --init-script <external phoneprobe.init.gradle> -PsoraLive2d=false -PsoraDebugVoiceLibs=<approved-jni> :app:assembleDebug. Exit 0, 1m 37s. External inputs and rollback APK retained outside Git in recovery/backend_46.

Preflight: `.venv/bin/python -m pytest tests/test_phone_update_preflight.py -q` — exit 0, 8 passed. Same package/signer, native/model byte checks, private filesystem permissions, fixed read routes and backup-failure install refusal.

Promotion: `.venv/bin/python scripts/promote_phone_debug_update.py --candidate <reviewed candidate> --previous <saved installed APK> --private-backup-parent <0700 home directory> --aapt <SDK aapt> --apksigner <SDK apksigner> --output <sanitized result> --apply` — exit 0. Full stopped-app backup verified before install; no uninstall or data clear. Private tar contents/snapshot hashes/credential remain outside Git. The preservation comparisons cover present persistent roots before launch, last 200 history entries through the API and both core block contents after launch. Cached/transient files are not backed up.

Read-only physical check: installed hash matches candidate; Memory opens and both editing controls are enabled. No owner edit, save or clear was invoked. Temporary UI XML removed; private text was not retained as evidence. A debug 16 KB library alignment notice was dismissed with OK only. Motorola reports 4096-byte pages. Voice bridge startup passed, but no new microphone/voice-quality test was performed.

Canonical sanitized results are adjacent JSON files. Historical candidate_validation.json records installed=false at preflight time; promotion_result.json records subsequent successful installation. Do not interpret the historical preflight flag as current device state.
