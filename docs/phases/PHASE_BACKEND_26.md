# Backend phase 26 — Scoped paired-device TLS transport

Starting checkpoint: `f7f5d345acee698b34c29f0e9a54cfff143e048f`. Status: verified in disposable backend tests and real loopback TLS on 2026-11-29.

## Implemented

- Extended the existing pairing store with replica grants that bind a paired device to its independent local replica ID, the receiver's current replica ID and explicit dataset permissions. Normal pairing alone does not enable replica transfer. Owner management remains loopback-only.
- Added owner bind-replica/unbind-replica commands. Changing either bound identity requires unbinding first. Unbinding disables this transport; full phone revocation also removes its grant. Untrusting the peer disables subsequent transfer. Existing paired-phone permissions otherwise retain their prior behavior.
- Registered only three JSON POST transport endpoints: status, dataset pull and dataset push. The private listener still requires TLS and scoped bearer authentication. Grants, account identity, dataset and bundle-source identity are checked before transfer. No remote owner/peer/configuration management was enabled.
- Added replica_transport.py and scripts/sync_paired_memory.py. The client uses private numeric HTTPS origins (RFC1918 IPv4 or loopback), a supplied CA, certificate hostname verification and TLS 1.2+. There is no plaintext fallback, redirect following, public-host endpoint or automatic credential forwarding.
- The client verifies its local account/peer approval and the remote bound identities, then pulls, pushes and observes accepted remote state. It processes all granted datasets by default, with explicit subset selection available. Conflicts remain for owner review; retrying interrupted work is idempotent. Pages and memory collections remain bounded.
- Peer profiles are owner-only files for this backend CLI stage. They hold a scoped pairing credential, fixed origin, per-origin CA and both expected replica IDs. Credentials are not command arguments or summary output. Native encrypted-profile integration is deferred.

## Verification

Exact commands: docs/verification/backend_26/EVIDENCE.md. Selected regression: exit 0, 231 passed, 1 optional live-model test skipped. A separate six-test CLI check passed after fixing the existing pairing manager's standalone import path. Both CLI help commands and Python compilation passed.

The real TLS qualifier used disposable certificates, separate account directories/processes, actual owner binding CLI and synchronization CLI, the existing private-listener middleware and real data readers. It verified bidirectional core/notes/archive/journal transfer, duplicate sync, independent local work while the other process was stopped, restart/retry, explicit conflict resolution and phone credential revocation. Untrusted CA and wrong-hostname certificates were rejected. Final exit 0; sanitized report: docs/verification/backend_26/tls_qualification.json.

Tests also verify pairing without a grant, unbind/untrust/revoke, dataset restrictions, source/owner identity mismatches, wrong local account, JSON/TLS/bearer requirements, scoped-phone rejection from owner APIs, redirect refusal and redacted CLI output. No original tests were deleted.

The initial direct pairing-manager --help exposed a pre-existing missing repository import path; the script now sets its root before importing desktop_paths. The corrected direct CLI was exercised by the final TLS qualifier.

## Boundaries and next work

This is explicit one-shot backend synchronization, not an installed Android feature or reconnect daemon. Qualification used TLS over loopback, not a physical Motorola or Wi-Fi network. No production pairing, listener, account data, phone app, voice preset or system trust store was changed. Disposable private keys/profiles were removed with the test directory; only sanitized evidence is committed.

All prior dataset/schema limits and exclusions still apply. There is no whole-library transaction or automatic conflict winner. Revocation stops future requests and does not erase already accepted memory. Setup spans pairing/trust stores and fails closed until all grant checks pass; repeated setup is supported. The existing listener remains opt-in.

Next backend milestone: secure enrollment/profile creation and explicit reconnect controls, removing manual profile-file preparation before final native/app integration. GitHub publication remains pending usable HTTPS authentication.

## Publication result

Implementation checkpoint 8758fbc is committed locally. GIT_TERMINAL_PROMPT=0 git push origin main reached GitHub and exited 128: HTTPS authentication unavailable, terminal prompts disabled. No successful publication or remote HEAD match claimed; upstream untouched.
