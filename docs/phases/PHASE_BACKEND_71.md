# Phase 71 — Restore phone-local Qwen on startup

## Finding

The Motorola contained `files/debug-voice/qwen.gguf` and saved Chat/Memory configuration, but the local model process had exited. The saved endpoint therefore pointed to a dead random loopback port and Chat produced no response.

## Change

Android startup now detects the imported Qwen model, starts the local authenticated OpenAI-compatible server, and reapplies the Chat/Memory binding before the embedded Sora backend is marked ready. This covers process/activity restarts without requiring another model import.

## Voice-pack distinction

The Voice Test activity intentionally requires a separate verified ZIP containing Whisper, reference audio, and the speech model files. `qwen.gguf` alone is a text Chat model and cannot satisfy that voice-pack contract.

## Pending acceptance

The updated phoneprobe APK builds successfully as `com.miru.companion.phoneprobe` version 1.3.0, SHA-256 `e483c85ff970c31788553d78a10585d8117ea33f563b385a65b6d795640ffafc`. It includes all 32 approved arm64 native libraries, pinned Vosk/JNA/ONNX runtime dependencies, the foreground wake model, and Hey Sora ONNX assets.

Recovered the complete 10-file voice pack from the verified phone backup. Each file matched the app’s packaged size/SHA-256 manifest. The ZIP was copied to `/sdcard/Download/Sora Voice Models.zip`, SHA-256 `f7ffe07442644e31f0e36ec8c5df9ead8d419ea3861b7c415736e42e46062d7f`.

Still pending: import that ZIP in Sora Voice Test, run the guarded APK update, cold-start Sora, and verify a real Chat reply. No APK update or voice-pack installation has been applied yet.
