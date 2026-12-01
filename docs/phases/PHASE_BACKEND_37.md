# Backend/native phase 37 — Phone-local review and handoff

2026-12-02. Baseline aa8d30cc8c0f6271ab140cfac06fa48afe3c82a7. Status: verified build and non-sending physical Motorola qualification.

Added a local-owner HTTP client, fixed dialer/SMS-composer policy, private generic notifications through the existing owner-enabled service and a notification-only native review Activity. No automatic call/SMS permissions, arbitrary intents, contact lookup, voice changes or final app redesign. The exact number/message is fetched on-device and shown before explicit confirmation/release; stale, expired, inactive-profile and already-released requests cannot launch again.

Final APK/instrumentation build passed offline in 2m 36s. All 15 Android unit tests and 79 selected backend/harness tests passed. With explicit owner readiness, the physical Motorola harness installed fresh disposable packages, ran both selected instrumentation methods successfully, removed them and verified the separate approved voice APK unchanged. Native notifications, exact review, cancellation, stale-notice denial, profile invalidation and restart persistence passed. External dialer/SMS starts were intercepted; neither real external app rendering nor sent communication is claimed.

Build/device commands and results: docs/verification/backend_37/EVIDENCE.md. Canonical physical report: motorola_phone_actions.json. This implementation is qualified but is not installed in the separate approved daily voice prototype; combined packaging and final app design remain deferred.
