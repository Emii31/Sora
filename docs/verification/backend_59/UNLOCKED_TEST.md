# Combined phone acceptance handoff

Pending, not passed. Requires owner-unlocked Motorola; no keyguard bypass.

1. Use the frozen **standard package** APK/test APK, never the daily phoneprobe test package.
2. Run from the project root:

```sh
PYTHONPATH=. .venv/bin/python scripts/qualify_phone_skills.py \
  --apk /mnt/data/Companion/recovery/backend_59/artifacts/skills-combined-review.apk \
  --test-apk /mnt/data/Companion/recovery/backend_59/artifacts/skills-combined-review-test.apk \
  --aapt /home/imam/Android/Sdk/build-tools/36.0.0/aapt \
  --raw-logs /mnt/data/Companion/recovery/backend_59/combined_ui_logs \
  --output /mnt/data/Companion/Miru/docs/verification/backend_59/device_combined_ui.json
```

The driver refuses a locked screen, existing disposable packages or occupied backend; it does not stop the daily app. It installs only temporary synthetic-account test packages, opens review/create/preview/run controls, checks cancellation and saved receipt recovery, and cleans up those packages. No recording, playback, real contacts or owner data.

3. Review the actual result. Any failure stays pending and must be repaired/requalified.
4. Only after passing: use the guarded updater with a fresh verified private backup for the separately prepared daily candidate. It must preserve installed identity, signer, native libraries, model and wake assets. Do not use a synthetic app APK for the daily app.
5. Owner live voice repair acceptance and actual spoken skill commands remain separate, human checks. Never enable listening automatically.

## Subsequent actual-device result

Owner unlocked the Motorola. The exact combined command above exited 0; both review and creation/preview/cancel/run/receipt-reopen flows passed. See device_combined_ui.json. Temporary apps removed; daily app not stopped or changed, no microphone/speaker/real owner data. Frozen daily candidate passed default strict validation: all 32 natives and model/wake assets unchanged, no exceptions. Live voice acceptance remains pending. Next Phase 60 guarded daily promotion with fresh verified private backup.
