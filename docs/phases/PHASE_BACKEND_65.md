# Phase 65 — Digest-pinned trusted skill sources

Status: implemented and host-verified; no phone deployment.

GitHub manifest import now requires an explicit owner-supplied SHA-256 pin. The downloaded bytes are hashed before schema acceptance and persistence; a missing, malformed, or mismatched digest rejects the import and leaves proposals unchanged. The verified digest is returned with the pending proposal source record.

No signature system, repository cloning, code execution, package installation, approval, activation, or native/core mutation was added. Imported skills remain subject to the existing proposal review and approval controls.

Verification: 38 focused tests passed across digest-pinned import, skill proposal/agent, and self-improvement paths.

Next boundary: optional signed-manifest support and a phone review surface; default remains deny-by-mismatch.
