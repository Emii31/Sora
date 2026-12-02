# Phase 44 — Functional native owner memory-sync controls

2026-12-02. Baseline 3bf9389905829d05db77cdb49e04b1c40037709b. Status: deferred by owner; implementation checkpoint, physical verification incomplete.

An exact /memory sync command opens a non-exported native Activity only from the active phone-local /app origin/profile. Opening controls/status makes only local-owner requests, not peer connections. Owner can copy the public phone replica ID, select one enrollment JSON through the system picker, enter the independently verified fingerprint and review the complete connection before Connect. A private CLI packs an existing short-lived invitation/public CA; prints the fingerprint separately, never exports owner/scoped credentials and refuses existing-file replacement.

The Activity holds the selected bundle only in memory, bounds it at 192 KiB, reads only content URIs and refuses multi-selection. Native preview validates fingerprint/CA, origin, invitation, local identity and grant without redemption/trust/state writes. Native enroll revalidates frozen reviewed data. Pending enrollment supports explicit resume. Ready connections start with no dataset selected; Review then Sync now are required for one transfer attempt. Local profile deletion has a separate warning/confirmation and does not imply remote revocation. Errors are generic; no private exception text or credentials are displayed. Lifecycle close invalidates the client; already accepted pages and potential redemption-before-save limitations remain.

63 focused tests passed, including actual Node command dispatch and local-only status/preview/CLI export checks. First cached full APK/unit build passed in 2m 37s with 23 Android unit tests. Final synthetic file-provider/owner-dialog test APK build is ongoing. Physical test will intercept the real picker and use only a synthetic bundle/peer, with explicit foreground readiness required. No final visual design, approved voice tuning or daily-use installation. Phase 39 secure-window limitation remains; flags requested but no screenshot protection claim.

## Foreground test readiness

Final instrumentation rebuild passed in 1m 37s (all tasks current); frozen DEX files contain SoraMemorySyncActivity, previewEnrollment, enrollViaOwnerReview and the test-only MemoryInviteFixtureProvider. Main template differs only by the exact /memory sync branch, 13 added lines; all other bytes preserved. 63 Python tests and 23 Android units passed. Requested owner readiness for a roughly two-minute foreground test; no physical UI pass claimed yet. Proposed command uses scripts/qualify_native_memory_sync.py with --controls-ui and frozen recovery/backend_44/artifacts APKs, temporary USB-assisted pinned TLS, intercepted picker, synthetic test-only file provider, full account/consent/restart/revocation checks and cleanup. No UFW change needed.

## Owner scope correction — 2026-12-02

The owner deferred Wi-Fi, multi-device and desktop work until the phone-only companion is ready. Stop all further synchronization qualification. Preserve this implementation on deferred/memory-sync-controls; return active development to main. This is not a completed phase.

63 source tests and 23 Android units passed. The first physical attempt timed out after the deliberately wrong fingerprint because its wait could select a hidden progress-dialog button; the test now requires visible Try again. The test-only rebuild passed in 1m 59s. The next attempt lost USB during enrollment; no complete UI pass. Last device inventory showed no test packages or reverse mappings, only the approved voice app. No daily voice installation or private voice data was changed. Further sync testing and the USB-cable question are no longer active requirements.
