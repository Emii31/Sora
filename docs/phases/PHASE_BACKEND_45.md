# Phase 45 — Phone-only saved-memory correction

2026-12-03. Status: verified in disposable physical phone build. Owner scope: standalone Motorola first; Wi-Fi, multi-device and desktop deferred.

## Existing foundation

Phone-first phase 17 added read-only Conversation and Memory dialogs in SavedCompanionView. Backend phase 19 added exact content/revision/limits and stale-safe PATCH /api/core-memory/<human|persona>, atomic persistence and protection from stale generated output. These are already implemented; do not repeat their backend construction or voice auditions.

## Bounded next work

Connect explicit per-block edit/clear controls to the existing phone memory view. Show exact current text, preserve revision, require review before destructive clearing and retain drafts on a conflict/error. Reject account changes while a view or request is active. Verify reload/restart and that ordinary conversations/approved voice settings stay intact. Use synthetic accounts in disposable test builds before any owner-authorized daily-app update.

No peer enrollment, LAN listener, Wi-Fi pairing, cross-device transfer, desktop work, new avatar/final layout or voice tuning. USB, when needed, is a development/test connection rather than an app dependency. No application change or physical verification is claimed by this planning checkpoint.

## Implementation checkpoint

CoreMemoryEditor connects the existing phone Memory button to exact per-block edits using the account-bound loopback client and current revision. Conflicts/errors keep the draft; reviewing latest content and explicitly choosing Keep my draft changes the baseline. Empty Save and the Clear button both require confirmation and affect only the selected block. Account/session changes and background/destroy close the private view. Closing/leaving discards unsaved edits; no auto-save or peer connection. Native UTF-8/codepoint validation matches Python limits and never trims/truncates owner text. The conversation renderer and approved voice runtime/settings remain unchanged.

32 backend tests, six qualifier safety/control-recovery tests and 26 Android unit tests passed. Cached offline APK build passed in 2m 7s. Synthetic Motorola qualification is running in fresh test packages; it uses an explicitly guarded debug-only host and bounded detached instrumentation to tolerate brief USB control resets. No Wi-Fi/tunnel, models, microphone or approved voice-data access. No physical pass or daily-app update is claimed yet.

## Final verification — 2026-12-03

All three Motorola cases passed: exact Unicode/whitespace edit, real stale-write refusal/draft retention, cancel/latest-review/rebase/save, empty-save and Clear confirmation/cancel, selected-block-only clear, unchanged seeded chat/archive, failed HTTP save fixture retaining draft, account-change closure, and fresh-process read-back of corrected/cleared blocks. 32 backend tests, six qualifier tests and 26 Android units passed. No Wi-Fi/peer/tunnel, microphone, model/voice tuning or real owner-data access. Test packages and detached logs removed; approved voice APK unchanged. Canonical evidence: docs/verification/backend_45.

This qualifies the editor, not an update to the installed daily voice app. Next phase 46 prepares a controlled in-place update using identical approved native voice binaries/settings, same package/signing identity and a private data backup before promotion. Do not uninstall the approved app or erase its models/history.
