# Phase 59 — Spoken pending skill preparation

Status: verified source/backend and combined foreground UI; owner live speech acceptance tracked separately. Baseline 392b394d2e05f723f5fa83ab1ac144115716ead3. Continue explicit sequential authorization while owner sleeps.

Add bounded completed-voice commands for listing skills and creating pending text/note checklist proposals. Exact canonical retries deduplicate metadata. No voice approval, selection, disable or execution; explicit native controls retain authority. Reuse completed-task acknowledgement/history and local-owner guard, no model inference, recording or speaker testing. Qualify synthetic completed-turn HTTP on the actual embedded phone backend without UI; retain all unlocked-UI/live-voice acceptance and final promotion gaps.

## Verified scope

- `spoken_skills.py` accepts bounded explicit list/create checklist requests only after the existing spoken task dispatch. Creation is pending metadata; no approval or execution is authorized by voice.
- Exact metadata repeats deduplicate. Unsupported/compound authority requests are rejected. Existing note/phone/reminder priority is preserved.
- `PYTHONPATH=. .venv/bin/python -m pytest tests/test_spoken_skills.py tests/test_spoken_tasks.py tests/test_voice_task_commands.py tests/test_skill_chat.py tests/test_skill_proposals.py tests/test_skill_input_preview.py tests/test_phone_skills_qualification.py tests/test_note_skill.py -q --tb=short`: exit 0, 108 passed.
- Cached Android unit/build run: 58 JVM tests, zero failures/errors/skips. Synthetic real Motorola completed-voice HTTP flow passed, including exact saved history reply, deduplication, pending listing and refused run. No microphone/speaker or real owner data was used.
- Extended combined foreground instrumentation compiled successfully (`:app:assembleDebugAndroidTest`, exit 0). Frozen standard-package app/test APKs live outside Git under recovery/backend_59/artifacts. This test has NOT run while the phone is locked.

## Evidence and remaining acceptance

Evidence: docs/verification/backend_59/{python_results.txt,jvm_results.json,device_spoken.json,combined_ui_build.json}. Original logs and APKs stay outside Git. Current daily installed app remains Phase 55 repair; no automatic listening, update or owner-data changes occurred here. Source/backend verified; foreground review, combined daily promotion, live speech recognition/voice acceptance remain pending. Final visual design is deferred.

## Subsequent actual-device result

Owner unlocked the Motorola. The exact combined command above exited 0; both review and creation/preview/cancel/run/receipt-reopen flows passed. See device_combined_ui.json. Temporary apps removed; daily app not stopped or changed, no microphone/speaker/real owner data. Frozen daily candidate passed default strict validation: all 32 natives and model/wake assets unchanged, no exceptions. Live voice acceptance remains pending. Next Phase 60 guarded daily promotion with fresh verified private backup.
