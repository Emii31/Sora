# Backend phase 22 — Offline core-memory replicas


Starting checkpoint: `7cd4ac53ccc20855c6f3e98c61321d3c0c058133`. Verified as one backend batch on 2026-11-29 with phases 22–24. No Android, desktop, avatar, speech-model or template changes.

## Implemented

Added memory_replica.py. Each account has a private SQLite replica identity, explicit approved peers, per-block causal version vectors, persistent deletion records and reviewable conflicts. Concurrent unequal edits never use timestamps or last-writer-wins. Equal-content edits merge their causal history. Repeated/out-of-order packets are safe. A reviewed resolution advances the local version and includes the chosen incoming history; other unreviewed conflicts remain.

Incoming keys are limited to human/persona, never interpreted as paths. Wire records contain memory content and causal metadata, not local account IDs, tokens or provider settings. Core-block projection uses the existing revision compare-and-set. A durable application intent recovers interruptions before/after JSON replacement; a concurrent local edit is preserved as a conflict. One active backend process owns each account database.

## Verification

20 protocol tests cover convergence, duplicates, restart identity, deletion versus stale replay, delete/edit conflicts, multiple unreviewed candidates, unknown/revoked peers, malformed packets/checksums, forged local versions, stale resolution and two interruption points. Included in the final combined run: 179 passed, 1 optional live-model skip, exit 0. Real two-process HTTP qualification also passed; see phase 24.

## Limits

Only the always-in-context human/persona blocks are synchronized. Clearing these is scoped, not global forgetting. Archival slots, journals, notes, identity and chat are not silently copied. Peers are explicitly approved identifiers; bundle checksums detect corruption, not cryptographic sender identity. Import remains an explicit owner action through loopback-only APIs. Tombstones are retained; device history is bounded to 64 IDs and active peer approvals to 32.
