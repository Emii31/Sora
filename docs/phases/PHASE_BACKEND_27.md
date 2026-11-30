# Backend phase 27 — Secure invitation enrollment and profile creation

Starting checkpoint: `f373290cbf6093f3805e0d10bbdedbaaec9e28db`. Verified on 2026-11-30 in disposable backend tests and real loopback TLS.

## Implemented

- Owner-only POST /api/pairing/replica-code issues a five-minute one-use invitation bound to the intended independent replica, current receiver identity and explicit datasets. Issuance approves that peer. A newer invitation invalidates the owner's previous unredeemed code.
- POST /api/pairing/replica-redeem is admitted by the existing opt-in private TLS listener. It verifies the bound replica, active account, unchanged receiver identity and current approval. Pairing credential, replica grant and transport-only role are created atomically with code consumption.
- Replica invitations cannot be redeemed through legacy pairing, and legacy invitations cannot be upgraded into replica grants. New credentials access only transport status/pull/push, not legacy chat/core-memory/notes routes. Existing phone pairings retain their earlier permissions.
- Added owner CLI issue-replica and ca-fingerprint. Invitations are private files, and codes/tokens are not arguments or terminal output. CA fingerprints use SHA-256 of the certificate DER and must be independently verified from the owner.
- Added enroll_paired_memory.py and replica_enrollment.py. Enrollment verifies a single CA against that fingerprint, uses private-origin verified TLS, checks identities/permissions, and writes a managed CA copy and compatible owner-only profile. It then verifies the grant and approves the receiver locally. Enrollment itself does not transfer memories.
- Profile publication uses an output lock, flushed atomic private files and a private pending record. Resume can finish after file-publication or verification interruption without redeeming the invitation again. Existing/changed profiles or CA copies are never overwritten. Ready-profile resume checks the existing enrollment without changing credentials.

## Verification

Exact commands are in docs/verification/backend_27/EVIDENCE.md. Selected isolated regression: exit 0, 251 passed, 1 optional live-model test skipped. New coverage includes invitation scope/expiry/replay/downgrade, owner reset, concurrent redemption, transport-only role, private profile publication, fingerprint rejection, resume and CLI redaction. No original tests were removed.

The real TLS qualifier ran the actual issue/fingerprint/enroll/resume/sync CLIs against disposable independent backend processes and certificates. Incorrect CA fingerprint caused no redemption; incorrect hostname caused no HTTP enrollment request. It verified private profile/CA output, replay refusal, no memory transfer during enrollment and subsequent four-dataset sync. A child process completed real TLS redemption, then simulated verification failure; a fresh CLI process resumed the saved credential without creating another device. Final exit 0. Sanitized report: docs/verification/backend_27/tls_qualification.json.

Python compilation, CLI help, whitespace and targeted secret checks passed. No real model, production account, physical phone, physical LAN, installed app or voice changes.

## Boundaries

This is a POSIX backend CLI flow, not native Android enrollment or a background reconnect scheduler. The private listener remains opt-in and is not started by enrollment. Private profiles are plaintext mode 0600 in this developer stage; native Keystore integration remains separate.

If the redemption response is lost before the private pending record is saved, the one-use invitation cannot recover the unknown credential. Request a new invitation and revoke an unused paired-device entry if needed. Disk failure before any pending-state persistence has the same limitation. No automatic credential replacement or destructive cleanup occurs.

All prior sync dataset limits/exclusions, explicit conflicts and revocation behavior remain. Next backend phase: bounded reconnect/synchronization control and status, before final native/app integration and hardware qualification. Publication remains pending usable GitHub HTTPS authentication.

## Publication result

Implementation checkpoint 4a57d6e is committed locally. GIT_TERMINAL_PROMPT=0 git push origin main reached GitHub and exited 128: HTTPS authentication unavailable, terminal prompts disabled. No successful publication or remote HEAD match claimed; upstream untouched.
