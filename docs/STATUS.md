# STATUS

- **Active scope**: Standalone Motorola phone only.
- **Phase**: Phase 71 startup repair built; guarded phone installation and live Chat/voice acceptance are pending.
- **Results**: 96 selected host tests passed and the complete Android app/test build passed. The real phone qualification passed model-generated code, automatic repair, retained regressions, failed-upgrade protection, rollback, natural coding request/deduplication, isolated JS timeout recovery, and process-restart persistence. Disposable packages/model were removed; no microphone, speaker, or owner data was changed. The last verified Phase 61 daily APK was restored after the ROM change (SHA256 ce992ab2); the new coding engine has not been promoted into it.
- **Limitations**: Owner chooses 15 or 60 minutes; no persistent enablement/automatic renewal. A short extended-mode check does not prove a full hour, all-day battery or Sora-only energy. Reports describe the last controlled stop, may be stale after abrupt process death and require freshness checks. Reminders stay paused; singing is unimplemented. One-time owner-approved cleanup removed seven older verified archive payloads (12.67 GB), preserving the newest three planned verified snapshots, newly verified update backups, every receipt and two unrelated incomplete-attempt archives. Backup capacity is now available; no automatic future deletion is authorized.
- **Next action**: In Sora Voice Test, import the verified ZIP from Downloads; then run the guarded APK update and verify a real Chat reply after restart. Do not silently self-edit from ordinary inability replies; final design/camera stay deferred.

## Phase 70 — Phone-local Qwen provider (2026-12-07)

Implemented a phone-only local provider path. The Android app can import a bounded `qwen.gguf` file through the system picker, start the existing local OpenAI-compatible coding endpoint, and bind its authenticated loopback connection to Chat and Memory without requiring remote API keys. Host tests passed and a fresh phoneprobe APK compiled with the approved native/wake assets. Physical installation, model import, and live phone conversation remain pending.

## Phase 71 — Restore phone-local Qwen on startup (2026-12-07)

The phone had `qwen.gguf` and saved provider settings, but the local model process was not running after an app/process restart. Android startup now detects the imported model, restarts its authenticated loopback server, and reapplies the Chat/Memory provider binding before Sora continues. Updated phoneprobe APK built successfully (SHA-256 `e483c85ff970c31788553d78a10585d8117ea33f563b385a65b6d795640ffafc`) with pinned Vosk/JNA/ONNX dependencies, 32 native libraries, foreground wake model, and Hey Sora ONNX assets. A complete voice ZIP was restored from the verified phone backup, checked against the app manifest, and copied to `/sdcard/Download/Sora Voice Models.zip` (SHA-256 `f7ffe07442644e31f0e36ec8c5df9ead8d419ea3861b7c415736e42e46062d7f`). APK update, in-app ZIP import, and real Chat reply remain pending.

## Phase 69 — Guarded daily promotion blocked (2026-12-07)

The Motorola was detected and a correctly identified phoneprobe candidate was built. The updater rejected it before backup/install because approved foreground-wake model assets were missing. No phone state changed.

## Phase 68 — Phone review bundle (2026-12-07)

Implemented and host-verified. The owner-authenticated read-only review endpoint returns proposal details, source provenance, current control state, and safe next actions. 41 focused tests passed; no approval or execution occurs through this route.

## Phase 63 — Explicit self-improvement bridge (2026-12-07)

Implemented and host-verified. Explicit owner phrases now submit bounded learned-capability requests to the Phase 62 coding/test/repair/rollback engine. Ordinary inability text does not trigger code generation. Requests involving Android, permissions, camera, microphone, phone actions, GitHub installation, native/core changes are staged for review/build rather than activated silently. GitHub skill import and signed core-source changes remain the next boundary.

## Phase 64 — Trusted GitHub manifest import (2026-12-07)

Implemented and host-verified. Explicit owner requests can fetch one bounded JSON manifest from raw GitHub and save it as a pending proposal. Repository/ref/path validation, size limits, schema validation, owner authentication, and no-execution/no-install guarantees are enforced. 57 focused tests passed.

## Phase 65 — Digest-pinned trusted sources (2026-12-07)

Implemented and host-verified. GitHub imports require a valid owner-supplied SHA-256 pin and verify downloaded bytes before parsing or persistence. Digest mismatches are rejected; verified source digests are recorded. 38 focused tests passed.

## Phase 66 — Trusted Ed25519 signatures (2026-12-07)

Implemented and host-verified. Signed manifests may include an Ed25519 public key and signature; the key must already be in the device trust allowlist and the signature must cover the exact downloaded bytes. No automatic key enrollment, approval, execution, or installation occurs. 40 focused tests passed.

## 2026-12-04 — Phase 53 foreground hands-free integration in progress

Optional debug runtime now connects the public Vosk wake model to the existing unchanged PCM utterance bridge. Owner Enable is required each foreground session; leaving/opening saved views/account changes stop wake, and reply playback pauses capture. Added explicit reviewed supplemental-library/model allowance to the updater; all existing native/model bytes remain mandatory. Update preflight tests: 12 passed. Isolated Android build and real production-decoder synthetic qualification are in progress; no daily installation, microphone activation or live wake acceptance yet.
