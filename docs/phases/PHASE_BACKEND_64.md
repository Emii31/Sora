# Phase 64 — Trusted GitHub skill manifest import

Status: implemented and host-verified; no phone deployment.

This phase adds a narrow, read-only bridge for explicit owner requests to import a declarative skill manifest from `raw.githubusercontent.com`. The importer validates repository/ref/path, caps the response at 32 KiB, requires the existing proposal schema, and stores only a pending proposal. It never clones, executes, installs packages, approves, activates, or changes native/core code.

Added:

- `github_skill_import.py` — URL validation, bounded fetch, JSON/schema validation, pending-proposal persistence.
- `github_skill_import_api.py` — owner-only `POST /api/self-improvement/github`.
- App registration and focused tests for traversal rejection, pending import, and non-declarative manifest rejection.

Verification: 57 focused tests passed across GitHub import, skill proposals/agent/drafting, and self-improvement. GitHub network fetching is mocked in tests; no external repository was imported.

Next boundary: signed/trusted-source policy and explicit owner review UI/voice flow before any approved skill can execute.
