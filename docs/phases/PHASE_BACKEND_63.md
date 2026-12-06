# Phase 63 — Explicit self-improvement orchestration

Status: implemented and host-verified; phone deployment is not included in this slice.

Phase 62 supplied bounded executable task modules. This phase adds the owner-facing bridge from a capability gap to that engine. Ordinary “I can’t do that” replies never trigger code generation. A deliberate request such as “Improve yourself so you can reverse text” is required.

- `self_improvement.py` parses explicit owner authorization, classifies bounded learned modules versus core/device changes, and submits only bounded requests to the tested coding-job engine.
- `self_improvement_api.py` exposes owner-only status and explicit admission routes.
- `spoken_code.py` recognizes explicit self-improvement phrases and preserves the completed-voice acknowledgement path.
- Android/core code, permissions, camera, microphone, phone actions, GitHub installation, and native changes are staged as `needs_staged_build`; they are never silently activated by this bounded module layer.

Verification: 58 focused tests passed across self-improvement, coding engine, coding jobs, spoken tasks, and voice task commands.
