# Backend phase 34 — Live model skill qualification

2026-12-01. Baseline 3f0b1587c70212502ef2a8ed63519f11d11ebe37. Qualification harness verified; live full-prompt case failed its time budget.

Added a disposable actual Sora system-prompt/agent-loop runner with only inspect_skills/propose_skill. Assertions check persisted pending capability/title and successful handlers; prose claims alone cannot pass. Duplicate, unsupported and casual scenarios are available but the baseline stopped after the first case timeout. No model quality pass is claimed.

30 selected harness/skill/owner-chat tests passed. Real installed qwen2.5:1.5b-instruct baseline exceeded 240 seconds (exit 124); Ollama warned it truncated 4,442 input tokens to 2,050. This is a reproducible local context/performance limitation, not a reason to alter the approved voice. The temporary synthetic account directory left by the original external timeout was removed; CLI now handles termination for normal cleanup and failure reporting.

Next authorized phase 35: compact explicit owner skill drafting, with bounded input and validated pending proposals; final UI, model downloads and voice settings remain outside scope. See docs/verification/backend_34/EVIDENCE.md.
