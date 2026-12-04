# Phase 54 evidence

Baseline: `984f1673788b56767b0f63bc7f2110df4c4b5a3e`. 2026-12-04.

- `jvm_results.json`: 31 tests, zero failures/errors/skips; final standard build exited 0.
- `updater_tests.txt`: `PYTHONPATH=. .venv/bin/python -m pytest tests/test_phone_update_preflight.py -q`, exit 0, 20 passed.
- `device_guard_results.txt`: exact two-case Android guard class in fresh `com.miru.companion` and `.test`, explicit disposable marker; 2 passed, packages removed. No microphone grant, personal audio, approved-app data or native voice worker startup.

Standard build uses the existing Python 3.12/JDK 21/Android SDK environment, offline Gradle and cached wake inputs:

```sh
./gradlew --offline --no-daemon --max-workers=2 -PsoraLive2d=false -PsoraBackgroundVoice=true -PsoraWakeRuntimeDir=/mnt/data/Companion/recovery/backend_52/artifacts -PsoraWakeModelDir=/home/imam/Projects/openwakeword-train/model/en/vosk-model-small-en-us-0.15 -PsoraOnnxWakeRuntimeDir=/mnt/data/Companion/recovery/backend_53_custom/artifacts :app:assembleDebug :app:assembleDebugAndroidTest :app:testDebugUnitTest
```

Raw build logs and APKs remain outside Git at `/mnt/data/Companion/recovery/backend_54/`. Daily build adds the existing phoneprobe init script and approved-jni input; review requires all 32 current libraries and every voice/custom/old-wake asset to remain identical, with no replacement/addition exceptions.

These checks do not establish actual screen-off recognition, playback, Stop behavior or battery endurance. Daily installation and owner acceptance are pending.

The call/audio-mode guard also runs while reply capture is paused, rather than waiting for the next microphone read. The final source is fingerprinted in `source_hashes.json`; the call-interruption patch requires the qualified rebuild before deployment. No real call was placed as part of testing.

Qualified rebuild including the call-interruption guard exited 0 (31 JVM tests again, zero failures/errors/skips). The frozen qualified APKs passed the same 2/2 Motorola guards again; their disposable packages were removed. `standard_artifacts.json` fingerprints these final test artifacts, rather than an earlier intermediate build.

`candidate_review.json`: qualified daily APK 8cf50c4785760373c8860ab3961d53b88bdf2e6713010be7f9a0b91bfa555c01 passed strict default updater review with all 32 natives/20 wake assets and approved voice-model manifest preserved; no addition/replacement exceptions. Source scanner exited 0. No daily installation or background microphone activation yet.

Guarded deployment is now verified by `promotion.json`; `post_update_defaults.json` independently verifies the installed hash, unchanged reminder preferences/profile and inactive background service. Earlier candidate_review.json records the pre-install review state. Backup refusal/source-change diagnostics are retained as evidence, not verified restore receipts. Owner screen-off acceptance remains pending.

`owner_live_acceptance.json`: owner confirmed actual locked-screen wake, same approved speaking voice and notification Stop. Independent post-Stop service absence verified. No diagnostic audio/raw transcript collection or all-day endurance claim. Optional lifecycle event extraction retained none; no counts inferred.

`failed_archive_cleanup.json`: explicit owner approval; fresh verified archive rehashed before removing only the failed/unverified copy. All nine verified backups preserved, failed-attempt metadata retained, about 2.4 GB host free after Btrfs accounting settled.
