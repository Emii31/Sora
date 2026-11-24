# Phone-first phase 3 — Real on-device chat timing

The full Python 3.12 Capacitor debug app sent its existing fast chat requests to a separate llama.cpp server on the Motorola. The app and inference server used Android loopback. The laptop did not run a backend or inference listener on either benchmark port. ADB staged the already downloaded model and sent synthetic HTTP test inputs from the Android shell. There was no ADB network forwarding. The test used a disposable app ID and account.

The model was Qwen2.5 1.5B Instruct from the existing Ollama cache. The model hash matched the Ollama manifest and the phone copy. The llama.cpp b11960 CPU server ran four inference and batch threads with a 2,048-token context and one session slot. The test configured the existing owner provider and enabled the existing fast local chat setting. The Android log confirmed `reactive_fast`. [llama.cpp chat endpoint](https://github.com/ggml-org/llama.cpp/blob/b11960/tools/server/README.md#post-v1chatcompletions-openai-compatible-chat-completions-api)

| Synthetic turn | Send to saved reply | Model prompt and decoding |
| --- | ---: | ---: |
| Greeting | 7.47 s | 3.70 s |
| Mention favorite color | 3.84 s | 1.84 s |
| Suggest a warm drink | 2.84 s | 1.04 s |
| Recall favorite color | 3.79 s | 1.86 s |
| Recall after app restart | 5.34 s | 1.80 s |
| Median | 3.84 s | 1.84 s |

The Android app persisted all five exchanges. Before and after force-stopping the app, Sora answered “Cobalt blue.” These are chat-history recall results with the inference server left warm. Cold server readiness took 3.52 seconds. Three short direct requests took 1.16, 0.74 and 0.73 seconds, with about 15 decoded tokens per second. The last two reused most of the repeated prompt. The app timing includes queueing, model execution, persistence, and the ADB polling interval. The known default quiet period is 1.5 seconds. The benchmark leaves timing attribution beyond the server's prompt and decode time for a later instrumented run.

The current text flow exceeds the two-second voice target without adding recognition or synthesis. Production model packaging, live microphone and voice delivery remain open. This phase leaves runtime defaults unchanged and removes the disposable model and app files from the phone.

## Verification

- From `/mnt/data/Companion/recovery/phase_phone_03`, ran `/mnt/data/Companion/Miru/.venv/bin/python -B verify_phone_chat.py`, exit 0. The harness staged the temporary app for the test, verified both loopback services, checked the exact persisted chat reply IDs, restarted the app, verified recall, then removed the app and model files. [Timings and results](../verification/phase_phone_03/motorola-text-chat.json)
- Ran `PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_android_embedded_shell.py tests/test_local_single_device_mode.py tests/test_chat_preflight_routing.py tests/test_ai_config.py tests/test_shared_provider.py tests/test_owner_ai_config.py tests/test_benchmark_chat.py`. 101 passed, exit 0.

## Handoff

Measure an explicit completed-turn path that avoids waiting for the existing chat batching timer while preserving normal chat behavior. Compare matched Motorola turns before adding speech. Keep the owner-approved speech configuration available for later playback testing.
