# Phase 62 — Real phone coding and self-repair engine

Status: verified on the reformatted Motorola in disposable apps; not deployed to the daily Sora app. Baseline 79ae162049154781225fe66cf439e1a36324f5e5.

Owner redirects priority explicitly: stop treating checklist configuration/tiny manual fixes as self-improvement. Build actual model-generated executable code, automated testing and repair, durable versions and rollback, phone-local and without changing the approved voice. Reminder live acceptance is deferred by this priority shift, not passed or a blocker.

Use AndroidX JavaScriptEngine 1.1.1 (stable) for out-of-process generated-code execution. Only bounded JSON is supplied, no owner credentials/files or device-action bridges. Fresh sandbox per evaluation, enforced heap/result/time bounds, no unsafe Python exec fallback. Generated task modules can be updated without rebuilding the app once this engine is installed. Compiled APK/core-native changes still require a build/update; do not claim unlimited autonomous APK mutation.

Deliver one substantial coding workflow: task/examples → local model source → external expected-output tests → bounded repair attempts → immutable version → explicit activation/rollback. Existing version regression cases must not silently disappear. Tests and execution authority are host-controlled, never model-reported success. No fake checklist substitution for code.

Official sources: https://developer.android.com/develop/ui/views/layout/webapps/jsengine and https://developer.android.com/jetpack/androidx/releases/javascriptengine .

## Implemented workflow

- `code_engine.py`: local model code generation; host comparison of JSON outputs; retries for malformed plans/source and failing execution; retained regression cases; immutable tested versions, source diffs, current-revision activation and previous-active rollback history. Old working code is kept on failed improvements. Conflicting changed expectations are refused rather than silently deleting regressions.
- `PhoneCodeSandbox.java`: out-of-process JavaScript engine, fresh state per evaluation, required heap/result bounds, two-second evaluation deadline and process close. Generated code never runs in Python and receives no app-file/credential/device-action bridge.
- `PhoneCodingModel.java`: reuses the existing approved public text weights/native worker in a separate on-demand authenticated loopback process. Random alias/key, no web UI, explicit readiness/identity check and cleanup. Native voice/ASR/speech worker bytes and settings were not changed.
- `coding_jobs.py`, `spoken_code.py`: background job admission, deduplicated pending requests, bounded queue, owner-session checks, interrupted-state reporting without automatic replay, progress/use/improve/previous-active rollback. Ordinary conversational inference routing stays unchanged. Natural-language example contracts are model-proposed and labelled accordingly, not owner-confirmed proofs.
- `code_engine_api.py`, `tools/learn_code.py`: owner API and agent tools for learning, execution, inspection and tested selection/rollback. Both typed and completed-voice coding requests reach the job workflow.

After deployment, functional phrases include “Learn a coding skill to reverse text”, “How is my coding task?”, “Use my latest coding skill on hello”, “Improve my latest coding skill: handle mixed case”, “Show my coding skills” and “Roll back my latest coding skill”. These operate on learned executable task modules. They do not rewrite the signed Android/native core, fetch arbitrary third-party skills or add phone permissions. Automatic routing of every unknown ordinary task is not yet implemented.

## Verified source checkpoint

`PYTHONPATH=. .venv/bin/python -m pytest tests/test_code_engine.py tests/test_coding_jobs.py tests/test_phone_coding_qualification.py tests/test_voice_task_commands.py tests/test_skill_agent.py tests/test_owner_ai_config.py tests/test_spoken_skills.py tests/test_spoken_tasks.py -q --tb=short`: exit 0, **94 passed**. Host model and execution adapters use test doubles; these tests establish controller/storage/auth/retry/queue/rollback behavior, not real phone inference or OS isolation.

Build: `env MIRU_BUILD_PYTHON=/mnt/data/Companion/recovery/phase_phone_02/toolchain/python/bin/python3.12 JAVA_HOME=/usr/lib/jvm/java-21-openjdk ANDROID_HOME=/home/imam/Android/Sdk timeout 360 ./gradlew --offline --no-daemon --max-workers=1 -PsoraLive2d=false -PsoraDebugVoiceLibs=/mnt/data/Companion/recovery/backend_55_repair/candidate-jni :app:assembleDebug :app:assembleDebugAndroidTest` from `miru-mobile/android`: exit 0, **1m7s** in the final cached run. First attempts exposed the library minimum SDK 26 and missing cached dependencies; corrected the SDK floor, fetched pinned build dependencies, and resumed a bounded cold DEX build successfully. No unsafe manifest override or global installation. The cached public Qwen weights match the previously approved size/SHA256 manifest.

Evidence: `docs/verification/backend_62/python_results.txt` and `STATUS.json`. Raw logs, thread sample, pre-edit copies and frozen APKs remain under `/mnt/data/Companion/recovery/backend_62/`, outside Git.

## Required real-phone qualification (pending)

The final guarded qualification passed on the reformatted Motorola. It installed only the standard disposable packages, staged the approved public model, exercised real generation/repair/rollback/natural-request/restart flows, and removed its packages/model afterward. The daily Sora app was absent after the ROM change, so no daily APK was installed or promoted.

Run from the project root after reconnection:

```sh
PYTHONPATH=. .venv/bin/python scripts/qualify_phone_coding.py \
  --apk /mnt/data/Companion/recovery/backend_62/artifacts/ready/coding-engine.apk \
  --test-apk /mnt/data/Companion/recovery/backend_62/artifacts/ready/coding-engine-test.apk \
  --model /mnt/data/Companion/recovery/phase_phone_03/stage/qwen.gguf \
  --aapt /home/imam/Android/Sdk/build-tools/36.0.0/aapt \
  --raw-logs /mnt/data/Companion/recovery/backend_62/ready_device_logs \
  --output /mnt/data/Companion/Miru/docs/verification/backend_62/device_coding.json
```

This is a substantial synthetic qualification, not a microphone test: actual isolated JS and runaway-code recovery; actual on-phone model-generated source; a deliberately injected faulty candidate repaired by the real model; held-out inputs; retained regression cases and rejected bad upgrades; exact prior-active rollback; natural completed-turn job acknowledgement/deduplication/progress/execution; and persistence after a real disposable-process restart. It guards package identities, prior installs, test port, public model checksum, temporary disk space, cleanup and daily APK preservation.

The real qualification evidence is `docs/verification/backend_62/device_coding.json`; host tests remain 96 passed after the qualification-harness fixes. A daily candidate still requires the standard fresh-backup guarded updater and the existing background/wake inputs; do not install the disposable coding APK as the daily app. No more manual reminder acceptance slices should block this coding priority. Keep full app-core patching/imported-skill acquisition as explicit remaining work rather than calling a sandboxed task engine unlimited self-modification.
