# Phase 31 verification

2026-12-01. Starting checkpoint: 8ece5e35bc2b12419b331905297b13aa9e245153.

With DATA_DIR set to a fresh temporary directory and PYTHONPATH=.:

```bash
.venv/bin/python -m pytest -q tests/test_note_skill.py tests/test_skill_proposals.py tests/test_manage_skills.py tests/test_notes_api.py tests/test_notes_chat.py tests/test_private_pairing_listener.py
```

Exit 0: 58 passed. Canonical output: test_results.txt. Existing test functions retained.

```bash
.venv/bin/python scripts/qualify_note_skill.py --output docs/verification/backend_31/http_qualification.json
```

Exit 0: real disposable owner HTTP backend, actual CLI proposal/preview/approval/run/control, process restart and persisted invocation replay. No production accounts/models/phone data. Temporary loopback listener used the authorized sandbox exception.

Python compilation, CLI help and git diff --check checked before checkpoint. Append-only history checked against the starting checkpoint.
