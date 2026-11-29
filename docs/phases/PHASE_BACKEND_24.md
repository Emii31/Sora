# Backend phase 24 — Owner CLI and independent-process qualification


Starting checkpoint: `7cd4ac53ccc20855c6f3e98c61321d3c0c058133`. Verified as one backend batch on 2026-11-29 with phases 22–24. No Android, desktop, avatar, speech-model or template changes.

## Implemented

scripts/memory_sync.py reads the existing local launcher credential from a supplied config and uses only 127.0.0.1. It supports identity, trust/untrust, export/import, private conflict review files and version-checked resolution. Credentials are not command arguments. Private output files are mode 0600, published only after complete writes and never overwrite existing files.

scripts/qualify_memory_sync.py launches two disposable localhost Flask processes with separate account roots. Curator background inference is disabled in this qualification only; the real authentication, core storage, APIs, CLI and HTTP stack are exercised. It terminates the processes and removes their temporary data afterward.

## Verification

3 CLI tests verify private complete output, existing-file preservation, malformed/oversized input and config credential use without printing memory/credentials.

`.venv/bin/python scripts/qualify_memory_sync.py --output docs/verification/backend_22_24/http_qualification.json`: final exit 0. Separate processes exchanged synthetic core memory, deduplicated imports, resolved offline conflicts, edited while the peer was stopped, preserved identity over actual process restarts and rejected stale resurrection after deletion/restart. The initial sandbox run could not bind sockets; an authorized loopback-only run was used. An initial qualification-script packet incorrectly came from the receiving replica; the fixture was corrected to replay the sender's packet. No protocol restriction was weakened.

Final isolated combined pytest run: 179 passed, 1 optional live-model skip, exit 0. Python compilation and CLI help passed. Exact command is in docs/verification/backend_22_24/EVIDENCE.md.

## Next

Add adapters for archival slots/journal/notes with their own revision and deletion contracts, then integrate the qualified exchange with device transport during the later app stage. Core exchange is not full account synchronization. No phone build, installation or live inference was performed.

## Publication result

Implementation checkpoint: `5003c68`. Reviewed local commit only. `GIT_TERMINAL_PROMPT=0 git push origin main` reached GitHub but exited 128: no usable HTTPS username/credential (terminal prompts disabled). Upstream untouched. Working source was clean after the checkpoint; publication remains pending authentication.
