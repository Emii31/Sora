# Backend phase 31 — Approved skills that save real notes

Date: 2026-12-01. Starting checkpoint: 8ece5e35bc2b12419b331905297b13aa9e245153. Status: verified for backend/API/owner CLI.

Added the bounded declarative notes.checklist capability to the existing immutable proposal, exact-digest approval and disable/selection framework. Approved settings contain a note title and optional heading; invocation supplies checklist text and a request UUID. No imported code, Python registry mutation or automatic approval. Existing text.checklist requests and CLI output remain compatible.

Preview identifies the proposed note title and personal_note.create side effect without writing notes. Actual execution checks approval/control again under a SQLite write lock, then commits the note and invocation ledger together using attached account-local rollback-journal databases with FULL synchronization. WAL or linked database paths fail closed. A stable request UUID cannot be rebound to another payload. Retries return the original note identity and preserve later owner edits; deleted notes are not recreated by replay. Disablement blocks new runs and replays. Notes are existing personal notes, eligible for the existing notes replica scope; skill approvals and execution ledgers remain local.

Verification: 58 selected tests passed, exit 0, covering compatibility, concurrent identical requests, revocation between validation/write, rollback after an injected ledger failure, malformed input, preview and owner access controls. Real disposable HTTP backends and owner CLI passed creation, approval, actual note persistence, process restart/retry, owner-edit preservation, disablement, restoration and deleted-note replay. Canonical records: docs/verification/backend_31. No production account, phone app, voice, UI or model changes.

Next authorized phase: owner-local explicit chat invocation of reviewed skills. It must reuse owner authority and exact version/digest controls, not let the model approve or install skills.
