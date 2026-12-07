# Phase 71 — Restore phone-local Qwen on startup

## Finding

The Motorola contained `files/debug-voice/qwen.gguf` and saved Chat/Memory configuration, but the local model process had exited. The saved endpoint therefore pointed to a dead random loopback port and Chat produced no response.

## Change

Android startup now detects the imported Qwen model, starts the local authenticated OpenAI-compatible server, and reapplies the Chat/Memory binding before the embedded Sora backend is marked ready. This covers process/activity restarts without requiring another model import.

## Voice-pack distinction

The Voice Test activity intentionally requires a separate verified ZIP containing Whisper, reference audio, and the speech model files. `qwen.gguf` alone is a text Chat model and cannot satisfy that voice-pack contract.

## Pending acceptance

Build/install the updated APK, cold-start Sora, and verify one real Chat reply. Voice testing remains blocked until the complete verified voice pack is available.
