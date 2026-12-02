# Phase 45 — Phone-only saved-memory correction

2026-12-02. Status: planned. Owner scope: standalone Motorola first; Wi-Fi, multi-device and desktop deferred.

## Existing foundation

Phone-first phase 17 added read-only Conversation and Memory dialogs in SavedCompanionView. Backend phase 19 added exact content/revision/limits and stale-safe PATCH /api/core-memory/<human|persona>, atomic persistence and protection from stale generated output. These are already implemented; do not repeat their backend construction or voice auditions.

## Bounded next work

Connect explicit per-block edit/clear controls to the existing phone memory view. Show exact current text, preserve revision, require review before destructive clearing and retain drafts on a conflict/error. Reject account changes while a view or request is active. Verify reload/restart and that ordinary conversations/approved voice settings stay intact. Use synthetic accounts in disposable test builds before any owner-authorized daily-app update.

No peer enrollment, LAN listener, Wi-Fi pairing, cross-device transfer, desktop work, new avatar/final layout or voice tuning. USB, when needed, is a development/test connection rather than an app dependency. No application change or physical verification is claimed by this planning checkpoint.
