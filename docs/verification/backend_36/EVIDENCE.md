# Phase 36 evidence

2026-12-02; baseline 5d8b9214d0a05c162b606e30b4b44a039e06bb35.

```bash
# Fresh temporary DATA_DIR and PYTHONPATH=.
.venv/bin/python -m pytest -q tests/test_local_phone_actions.py tests/test_local_phone_actions_api.py tests/test_phone_drafts.py tests/test_skill_agent.py tests/test_reminders_api.py
PYTHONPATH=. .venv/bin/python scripts/qualify_local_phone_actions.py --output docs/verification/backend_36/http_qualification.json
```

Both exit 0; 71 tests passed (test_results.txt). Real HTTP/process-restart evidence is http_qualification.json. Synthetic accounts, numbers and Unicode messages only; fixture clock injects only the phone store clock. No LLM, production data, phone UI, call or sent SMS. One-time descriptor release and exact confirmation/cancellation/expiry were verified. Python syntax, whitespace, secret scan and append-only history checked before checkpoint.
