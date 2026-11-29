# Backend phase 25 — Notes, archival memory and journal replica adapters

Starting checkpoint: `f76fe45ef16c92d4cca43d3a47299d84117e7da9`. Verified in isolated backend tests and disposable HTTP processes on 2026-11-29.

## Implemented

- Added typed projections in memory_sync_adapters.py for personal notes, canonical managed slots, supported standalone Markdown, and structured journals with their Markdown twins.
- Notes retain their UUID and creation time; each receiver uses its own SQLite note revision. Existing CRUD and stale-revision checks continue to work.
- A slot is one logical metadata/text record. A journal is one JSON/Markdown record. Durable apply intents can finish an interrupted pair write, or preserve a competing owner edit as a conflict. Imports regenerate the derived memory index.
- Pending imports and failed index rebuilds recover before ordinary memory-consuming account routes, including chat, notes, journals and core memory. Recovery failure returns 503 rather than exposing unfinished memory. Authentication and pairing management remain usable.
- Generalized the existing causal replica engine without expanding the core-only wire scope. All datasets use the same account replica identity and approved peers, with separate scoped journals. Peer revocation applies on subsequent requests to every dataset.
- Added paged dataset export/import/conflict/resolve APIs under /api/memory-sync/datasets/{notes|archive|journals}/. Pages carry at most four logical records. A snapshot token rejects a collection whose source changed between pages. Omission from a page is not deletion; explicit tombstones persist.
- Extended the owner CLI with --dataset. It collects complete private packages before publishing files, preserves existing files and accepts resumable page replay. No credentials or account configuration are exported.

## Verification

The exact regression command is recorded in docs/verification/backend_25/EVIDENCE.md. Exit 0: 200 passed, 1 optional live-model test skipped. New coverage includes 25 dataset tests, two paged CLI tests and a core-scope compatibility test; all existing test functions were retained.

The dataset HTTP qualifier used two independent disposable Flask processes, real account authentication, the actual CLI and existing data readers. It verified six notes spanning two pages, slot metadata/text, journal JSON/Markdown, shared peer identity, note conflicts/resolution, process restart persistence and deletion versus stale replay. Final exit 0. The existing core-memory HTTP qualifier also passed unchanged in scope. Sanitized reports are stored beside EVIDENCE.md.

Injected failures verify recovery between pair writes, preserving owner edits after an interruption, retrying a failed index rebuild, invalid data rejection, symlink/path traversal protection and peer revocation. No live model or installed Android testing was claimed. Python compilation and CLI help passed.

An initial test command referred to nonexistent tests/test_journal_generation.py and exited 4 without running tests. It was corrected to the existing tests/test_journal.py before the passing runs.

## Storage and bounds

Account-local memory_replica_{notes|archive|journals}.sqlite3 holds each dataset's vectors, conflicts and intents. The core store remains the identity/peer authority. The existing journal changes are coordination locks and wrappers; existing journal formats and schedules are preserved.

Supported records are at most 65,536 characters. Dataset requests are bounded to 2 MiB, four records per page; private CLI packages are bounded to 32 MiB. Interrupted package imports can be replayed but are not atomic across all pages. Causal history/device/conflict limits from the prior phase still apply. Snapshot paging currently scans the supported dataset on each page; very large libraries need later profiling/incremental optimization.

## Explicit boundaries

Sync includes registered canonical slot main files and metadata plus Markdown under people/projects/topics/self/patterns/commitments, excluding orphan main.md files. Noncanonical legacy slot paths fail closed instead of being rewritten. Legacy Markdown-only journals are not migrated. Derived index.md is regenerated rather than copied. Runtime writer queues, account files, credentials, providers, models, uploads, identity fields and raw chat history are not copied by these adapters.

This is explicit owner-managed portable exchange. Bundles are private plaintext, not encrypted or signed. Global forgetting and erase-across-all-devices semantics are separate; clearing a whole account locally resets its replica stores and requires peer setup again. No new LAN service, automatic device transport, UI design, APK build/installation or voice changes were made.

Next backend milestone: scoped device transport using the existing local pairing/TLS boundary, while keeping the phone independent and final app integration deferred. GitHub publication remains pending usable HTTPS authentication.

## Publication result

Implementation checkpoint b1334ab is committed locally. The authorized origin-only push reached GitHub and exited 128 because HTTPS authentication is unavailable (terminal prompts disabled). No remote HEAD match or successful publication claimed; upstream untouched.
