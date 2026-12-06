# Phase 70 — Phone-local Qwen provider

## Scope

Make the existing phone-local Qwen coding runtime usable as the normal local Chat and Memory provider, without requiring remote API credentials.

## Implemented

- Added a bounded Android system-picker import for `qwen.gguf` into app-private storage with atomic replacement and size validation.
- Added a loopback-only provider bridge that binds the running local OpenAI-compatible endpoint to shared provider configuration and Chat/Memory model selections.
- Added an Android-only API setup action: “Use Phone-Local Qwen”.
- Preserved the existing coding endpoint, authentication, routes, storage keys, and remote-provider behavior.
- Added focused host tests for valid binding and rejection of non-phone endpoints.

## Verification

- `PYTHONPATH=. .venv/bin/python -m pytest tests/test_phone_local_provider.py -q` — 4 passed.
- Offline Android `:app:assembleDebug` — succeeded.
- APK: `com.miru.companion.phoneprobe`, version 1.3.0, SHA-256 `94958ccda220247d89a17319d5c8d8c4a425fcb7f51d05e7feb6f424b5d5bd1a`.
- APK contains the approved arm64 voice libraries and wake assets.

## Pending acceptance

Install only after owner review, import the model on the phone, start local mode, and verify a real Chat and Memory turn. This phase is host-verified, not phone-accepted.
