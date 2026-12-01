# Phase 33 verification

2026-12-01; baseline b091973ee83d1329c16a90b2f720c54a01a8a9d2.

With fresh temporary DATA_DIR and PYTHONPATH=.:

```bash
.venv/bin/python -m pytest -q tests/test_skill_agent.py tests/test_skill_chat.py tests/test_note_skill.py tests/test_skill_proposals.py tests/test_manage_skills.py tests/test_chat_preflight_routing.py tests/test_fast_local_chat.py
.venv/bin/python scripts/qualify_skill_agent.py --output docs/verification/backend_33/http_qualification.json
```

Both exit 0. Canonical pytest output: test_results.txt, 80 passed and one optional live-model skip. Canonical real HTTP/background-thread qualification: http_qualification.json. Used synthetic disposable accounts and data, the real tool registry, explicit fixture-owner API approval/disablement and a separate-process restart. No model inference, personal notes, production data or phone access. A temporary test-only route is injected in the subprocess harness, never production app.py.

Unit tests cover actual receive_chat_message authority capture without persistence, direct-owner transport checks, context reset, mixed/unverified batch denial, malformed inputs, unsupported capabilities and preservation of reviewed decisions. Fast mode remains tool-free. Compilation, secret scan, whitespace and append-only history checks run before checkpoint.
