# Phase 40 verification — 2026-12-02

Baseline: d0172baebe1d7be9e28222b1454cdeeb0b709fc3. Recovery originals: /mnt/data/Companion/recovery/backend_40/before.

## Unit/API regression

```sh
PYTHONPATH=. .venv/bin/python -m pytest tests/test_named_phone_commands.py tests/test_local_phone_actions_api.py tests/test_local_contacts_api.py tests/test_local_contacts.py tests/test_local_phone_actions.py -q
```

Exit 0; 70 passed in 5.82s. Actual authenticated /api/chat requests; model entry point configured to fail if reached. Tests preserve exact SMS text and immutable recipient snapshot; refuse ambiguous/partial/missing/deleted/stale contacts and invalid/unauthorized operations. Existing test functions unchanged.

## Separate-process HTTP/restart

```sh
PYTHONPATH=. .venv/bin/python scripts/qualify_named_phone_commands.py --output docs/verification/backend_40/http_restart.json
```

Exit 0, ok:true. Temporary directory/account and real loopback HTTP processes. Restart preserves original SMS draft and identical UUID retry. Full-width alias resolves; multiline Bengali/English whitespace preserved. Duplicate alias refuses a second draft. No history writes, model inference, real contacts, device interaction or communication. Process/data cleanup in finally/TemporaryDirectory.

## Limits

Source backend verification, not deployment in the installed phone app. No real calls/texts or native manufacturer picker grant tested. Phase 39 native review was physically qualified separately; its retained strict secure-window diagnostic failed. No screenshot protection or blanket zero-risk claim. Approved voice and final app design untouched.
