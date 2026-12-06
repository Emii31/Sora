# Phase 69 — Guarded daily candidate promotion

Status: blocked before backup or installation.

The Motorola was visible and a correctly identified `com.miru.companion.phoneprobe` candidate was built. The first candidate was rejected because four approved JNI libraries were missing. A corrected rebuild restored all 32 approved native libraries and produced candidate SHA-256 `c25d85058635d4e0824e78e9aec016de8082dfa7f0345d15a642904377fffb29`.

The guarded updater then rejected the candidate before creating a backup because the approved foreground-wake assets (`assets/foreground-wake/manifest.json` and model files) were absent. No backup, installation, data change, or phone mutation occurred. The missing wake runtime/AAR inputs must be restored from a verified source before retrying promotion.
