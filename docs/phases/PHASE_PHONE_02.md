# Phone-first phase 2 — Full Android build with Python 3.12

The Android build uses the configured Python 3.12. If `MIRU_BUILD_PYTHON` is unset, Chaquopy locates a matching interpreter on the path. This removes the previous implicit fallback to the desktop Python 3.11 virtual environment. The build requires JDK 21 for the Capacitor Java sources. [Chaquopy build Python documentation](https://chaquo.com/chaquopy/doc/current/android.html#buildpython)

The standard Android build skips the Live2D wallpaper when its separately supplied Cubism SDK files are missing. The merged manifest disables the wallpaper service and the native bridge reports that the feature is unavailable when requested. Supplying the SDK restores the existing build path. Use `-PsoraLive2d=true` to require the SDK or `-PsoraLive2d=false` to explicitly build without it. No Cubism SDK was bundled.

Android standalone operation uses a dependency set without Paramiko. SSH server setup from Android directs the owner to the laptop, and the desktop keeps its existing provisioning dependencies. Connecting to an existing server is still available.

## Build from the Sora checkout

Use Android SDK Platform 35, a JDK 21 installation and a Python 3.12 interpreter. Set `ANDROID_HOME` to your Android SDK if the checkout has no local SDK path.

```sh
cd miru-mobile
npm ci --ignore-scripts --no-audit --no-fund
./node_modules/.bin/cap sync android
cd android
JAVA_HOME=/path/to/jdk21 MIRU_BUILD_PYTHON=/path/to/python3.12 ./gradlew --no-daemon --max-workers=2 :app:assembleDebug
```

## Verification

- In `/mnt/data/Companion/recovery/phase_phone_02/worktree/miru-mobile`, ran `npm ci --ignore-scripts --no-audit --no-fund` with the adjacent phase npm cache and `./node_modules/.bin/cap sync android`. Both exited 0. Built with Gradle 8.11.1, JDK 21, Chaquopy 17.0.0, and a checksum-verified host Python 3.12.16.
- Built the APK with a temporary app ID using `:app:assembleDebug`, exit 0. Restored the standard app ID in the isolated checkout and rebuilt with `--offline --no-daemon --max-workers=2 :app:assembleDebug`, exit 0. Both APK signatures passed `apksigner verify`. The standard APK SHA-256 is `fe098f3152aa8150acd7d54eca2ba76791256cba0dbe1e814f6af83315ad34c4`. APK inspection found the arm64 Python 3.12 library and confirmed that the Live2D wallpaper service is disabled in this build.
- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_android_embedded_shell.py tests/test_client_provisioning.py tests/test_notes_api.py tests/test_notes_chat.py tests/test_local_single_device_mode.py tests/test_skill_proposals.py`. 106 passed, exit 0.
- The first attempt stopped before installation when USB disconnected. After reconnecting, ran `/mnt/data/Companion/Miru/.venv/bin/python -B verify_production_notes.py` in `/mnt/data/Companion/recovery/phase_phone_02`, exit 0. The signed full Capacitor Python 3.12 APK used a temporary app ID. The real main activity started its embedded backend, which created a Unicode note and returned the same contents, ID and revision after force-stop and relaunch in a new process. The database had mode `0600`. Unauthenticated note access returned 401, and the Android SSH setup route directed the owner to the laptop. The test used Android loopback with no laptop service or ADB forwarding, and uninstalled the temporary package. The probe APK SHA-256 was `5d36ed1ddca4e8140a65e2d2079fc84700fd42e9050b062fd04e5428a867556b`. [Device evidence](../verification/phase_phone_02/full-app-local-notes.json)

## Handoff

Measure actual phone-local chat inference before integrating live voice. The production APK is a debug build. Release signing and the Live2D-enabled build were not tested.
