# Backend phase 23 — Account-isolated replica APIs


Starting checkpoint: `7cd4ac53ccc20855c6f3e98c61321d3c0c058133`. Verified as one backend batch on 2026-11-29 with phases 22–24. No Android, desktop, avatar, speech-model or template changes.

## Implemented

Registered memory_sync_api.py under /api/memory-sync. GET identity; POST peers; DELETE peers/<replica_id>; POST export; POST import; GET conflicts; POST resolve. These routes require the current account's bearer credential and a direct loopback connection. Query-string credentials, admin fallback, existing scoped phone credentials and remote owner-management requests do not grant access. Existing private pairing permissions are unchanged.

Bodies are bounded to 128 KiB and validated before accepting records. Responses use no-store. Storage failures produce a generic 503 without exposing private content. Conflicts require the latest reviewed local version; stale resolution returns 409.

## Verification

9 Flask API tests exercise independent account directories, explicit peer approval/revocation, no credential/account-ID copying, legacy core routes, offline conflicts/resolution, stale deletion replay, local bearer-only access, malformed/oversized bodies and rejection of implicit paired-phone access. Included in the final combined run: 179 passed, 1 optional live-model skip, exit 0. Initial cache-header assertion was corrected to accept the application's stricter no-store/no-cache header; no caching protection was removed.

These APIs are backend source only. No claim of deployment into the installed Android prototype, automatic pairing or background Wi-Fi sync.
