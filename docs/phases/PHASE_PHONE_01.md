# Phone-first phase 1 — Standalone Android note persistence

A separate debug APK used the production `miru_android_runtime.py` entry point and the production notes API. The Motorola bootstrapped a fresh local account, created a synthetic Unicode note and recovered its exact contents, ID and revision after starting a different app process. The database was in the APK's private account directory with mode `0600`.

The embedded backend bound to Android's `127.0.0.1`. The Python test rejected non-loopback connections and address resolution. The laptop had no listener on the test port, and there was no ADB forwarding in either direction. USB installed and invoked the test package. The trial left the phone's radio settings and existing app data intact. Account provisioning without the test's Android client secret returned 403. Note requests without an account credential returned 401. The test APK and its data were removed.

## Build scope

The disposable arm64 build used Chaquopy 17.0.0 with Python 3.11 and locally available Android build tools. The full app config uses Python 3.12. Chaquopy requires a matching major/minor Python on the build host for dependency packaging. The initial Python 3.11 probe build with the complete Android requirements failed because Android's available `bcrypt` wheel did not satisfy `paramiko==5.0.0`. Omitting the SSH provisioning dependency from the probe let the notes-only build succeed. Production Gradle settings and requirements were untouched. The production Capacitor APK, UI, and local voice were outside this verification. [Chaquopy build Python documentation](https://chaquo.com/chaquopy/doc/current/android.html#buildpython)

## Verification

- From `/mnt/data/Companion/recovery/phase_phone_01/probe`, ran isolated Gradle 8.11.1 with `--no-daemon --max-workers=2 assembleDebug` and the adjacent `gradle-cache` as `GRADLE_USER_HOME`. The initial run exited 1 on the SSH dependency. The isolated retry exited 0. The signed APK SHA-256 was `363743756fbe30b85b9a54aa94e1c344c3c1240d69198d7bd3a90be6a2b3ac1f`.
- From `/mnt/data/Companion/recovery/phase_phone_01`, ran `/mnt/data/Companion/Miru/.venv/bin/python -B verify_on_motorola.py`, exit 0. The harness compared the note ID and revision across distinct Motorola processes and removed the probe package. [Phone evidence](../verification/phase_phone_01/local-notes.json)
- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_android_embedded_shell.py tests/test_notes_api.py tests/test_notes_chat.py tests/test_local_single_device_mode.py tests/test_skill_proposals.py`. 64 passed, exit 0.

## Handoff

Make the standalone Android build reproducible with the production Python version and separate its required dependencies from optional SSH provisioning if the Android wheel constraint persists. Keep this phone-local notes check as a smoke test before moving to on-device chat and voice. Existing laptop data has not been migrated.
