# Phase 34 evidence

Commands from repository, with fresh temporary DATA_DIR for pytest and PYTHONPATH=.:

```bash
.venv/bin/python -m pytest -q tests/test_skill_model_qualification.py tests/test_skill_agent.py tests/test_skill_chat.py
PYTHONPATH=. timeout 240 .venv/bin/python scripts/qualify_skill_model.py --cases 1 --output docs/verification/backend_34/baseline_model.json
```

Tests exit 0: 30 passed (test_results.txt). Live baseline exit 124: 240-second budget expired, no completed case verified. The original buffered log was empty; baseline_result.json is an explicitly recorded outcome summary, not fabricated model output. Observed temporary Ollama server warning: 4,442 input tokens truncated to 2,050. Existing installed model only; loopback/cloud-disabled server; isolated synthetic account. The updated runner handles SIGTERM and emits a failure report after cleanup. Full registry, full HTTP chat and physical phone were not qualified here.
