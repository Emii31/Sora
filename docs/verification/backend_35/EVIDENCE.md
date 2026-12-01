# Phase 35 evidence

2026-12-02; baseline a280c1f70ce53a908f92d42e6e00f62b2bba0edc.

```bash
# Fresh temporary DATA_DIR and PYTHONPATH=. for tests
.venv/bin/python -m pytest -q tests/test_skill_draft.py tests/test_skill_model_qualification.py tests/test_skill_agent.py tests/test_skill_chat.py tests/test_note_skill.py tests/test_skill_proposals.py tests/test_manage_skills.py
PYTHONPATH=. .venv/bin/python -u scripts/qualify_skill_draft.py --output docs/verification/backend_35/local_model.json
PYTHONPATH=. .venv/bin/python -u scripts/qualify_skill_draft.py --case text --output docs/verification/backend_35/final_text_model.json
```

Regression exit 0: 88 passed (test_results.txt). Corrected actual local-model run exit 0: note, text and unsupported cases passed; local_model.json plus local_model_run.txt. Initial unconstrained JSON-only run exit 1: malformed text draft was rejected safely; retained local_model_initial.json and local_model_initial_run.txt. No false success claims or dropped evidence.

The final targeted text run verifies the former failure against the final actual-client endpoint check. All live runs use installed qwen2.5:1.5b-instruct, temporary account/data, real local inference and existing authenticated Flask chat route; no mocked model output, notes, history, production data or phone changes. No full companion-agent, final app or voice latency qualification. Compilation, whitespace, secret scanner and append-only history checks run before checkpoint.
