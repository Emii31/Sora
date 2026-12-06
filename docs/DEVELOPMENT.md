# DEVELOPMENT.md - Sora Development Environment

## Environment Setup
- **Interpreter**: Python 3.11.18 (System provided `/usr/bin/python3.11`).
- **Isolation**: Project-local `.venv`.
- **Environment Path**: `/mnt/data/Companion/Miru/.venv/`

To recreate:
```bash
/usr/bin/python3.11 -m venv .venv
.venv/bin/python -m pip install -U pip
.venv/bin/python -m pip install -r requirements.txt
```

## Testing
- **Command**: `.venv/bin/python -m pytest tests/test_prompt_json_parse.py tests/test_no_secret_leakage.py tests/test_identity_aliases_cascade.py -q`
- **Result**: 21 passed.

## Local Smoke Testing
To run an isolated backend smoke test on localhost only (`127.0.0.1:5000`) using a managed disposable `DATA_DIR` and foreground launcher lifecycle:
```bash
.venv/bin/python scripts/dev_local_smoke.py
```
URLs for local access:
- Marketing page: `http://127.0.0.1:5000/`
- Companion interface: `http://127.0.0.1:5000/app`
- Welcome / Login interface: `http://127.0.0.1:5000/login`
- Health check: `http://127.0.0.1:5000/api/health`


## Reproduce the qualified recognition worker (2026-12-06)

Use existing cached Whisper/NDK inputs; no download or system install is needed. The final NDK stripping step is required for exact APK byte comparison. Example from the repository root:

```bash
bash scripts/android_voice/build_asr_worker.sh \
  /mnt/data/Companion/recovery/phase_04_66/whisper.cpp-1.8.5 \
  /mnt/data/Companion/recovery/phase_04_66/whisper-build \
  /home/imam/Android/Sdk/ndk/27.3.13750724 \
  /mnt/data/Companion/recovery/backend_55_repair/artifacts/asr-worker-256-reproduced 256
```

Omit the final argument to build the original 512 floor. Public synthetic fixture generator: `scripts/generate_public_asr_fixtures.py OUTPUT`. Generated-only Android test: `PublicSpeechWindowInstrumentedTest`, marker-guarded fresh offline package, microphone permission absent. Exact qualification runner is preserved outside Git at `/mnt/data/Companion/recovery/backend_55_repair/run_production_worker_check.py`. Never run the consented-private-clip test without new specific consent; that old clip is deleted. Phase handoff and numeric reports are under docs/phases/PHASE_BACKEND_55_REPAIR.md and docs/verification/backend_55_repair/.
