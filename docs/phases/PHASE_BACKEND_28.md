# Backend phase 28 — Bounded reconnect control and private sync status

Starting checkpoint: `a8f5da84714b4a5dedae1456f28e87c9a14597c9`. Verified 2026-11-30.

## Implemented

- Explicit sync CLI accepts 1–5 attempts (default one) and a finite 0–10 second delay. No daemon, scheduler, autostart or new listener.
- Peer connection loss/timeouts/incomplete responses and HTTP 502/503/504 may retry. Local connection refusal/timeouts/incomplete responses may retry. Authentication, revoked grants, changed identities, certificate/TLS failures, malformed responses, snapshot conflicts and other HTTP errors stop for review. Retry does not enroll, renew credentials, widen scope or resolve conflicts.
- Each attempt reruns identity, trust and grant checks. Causal imports preserve accepted changes; repeating a partial sync is safe. A lost push response after an accepted notes write is tested without duplicates or lost edits.
- Private POSIX per-profile lock rejects concurrent runs, including path aliases. Atomic mode-0600 status snapshots contain timestamps, attempt counts, state and validated integer conflict counts, never credentials, memory content or exception text. Linked/non-private control files are rejected.
- Read-only `--show-status` needs no credentials, profile contents or network. Ctrl+C records cancellation and exits 130. Conflicts report `needs_review`, not automatic resolution.

## Verification

- Selected isolated regression: 284 passed, 1 optional live-model skip, exit 0. Final targeted checks after narrowing malformed-response handling and validating status summaries: 74 passed, exit 0.
- Real disposable loopback TLS/process qualifier: exit 0. Three offline attempts exhaust; local notes remain usable; restart followed by explicit retry converges. Conflicting edits remain reviewable; revoked credentials stop on the first attempt even with five allowed attempts. Wrong CA/hostname rejection and four-dataset bidirectional transfer remain verified.
- Compilation, CLI help, history-prefix and whitespace checks passed. Evidence and exact commands: `docs/verification/backend_28/EVIDENCE.md`.

## Boundaries

Status describes the last recorded run, not a live service or proof of continuous connectivity. SIGKILL/power loss can leave a stale running/retrying snapshot; the OS releases the lock and a later explicit run replaces that snapshot. Ctrl+C is supported; SIGTERM/power-loss status finalization is not promised. Attempt limits bound retries, not total transfer duration; existing page/size limits and per-request timeouts remain.

The full multi-dataset exchange is not one transaction. Accepted pages persist on cancellation/failure and are reconciled during later attempts. Existing dataset exclusions and explicit conflict review remain. Plaintext private profiles are developer-stage POSIX files; Android Keystore/native integration and actual Motorola/private-LAN qualification are still deferred. No app, approved voice, production memory or model changes.

Implementation is ready for a local checkpoint; origin publication requires working HTTPS authentication.

## Publication result

Implementation checkpoint: 4871822. Normal origin-only push exited 128: GitHub HTTPS authentication unavailable with terminal prompts disabled. Local checkpoint retained; no remote publication or matching remote hash claimed. Upstream untouched.
