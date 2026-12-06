import importlib
import importlib.util
import json
from pathlib import Path

import pytest


_RUNTIME_PATH = Path(__file__).parents[1] / "miru-mobile/android/app/src/main/python/miru_android_runtime.py"


def _runtime_module():
    spec = importlib.util.spec_from_file_location("miru_android_runtime_test", _RUNTIME_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_phone_local_provider_binds_shared_chat_and_memory(monkeypatch):
    runtime = _runtime_module()
    calls = []

    class FakeConfig:
        @staticmethod
        def update_shared_config(payload):
            calls.append(("shared", payload))
            return {"ok": True}

        @staticmethod
        def update_tier_config(tier, payload):
            calls.append((tier, payload))
            return {"ok": True}

    monkeypatch.setitem(__import__("sys").modules, "ai_config", FakeConfig)
    result = runtime.configure_phone_local_provider(json.dumps({
        "host": "http://127.0.0.1:43123/v1",
        "api_key": "phone-secret",
        "model": "sora-phone-qwen",
    }))

    assert json.loads(result) == {
        "ok": True,
        "host": "http://127.0.0.1:43123/v1",
        "model": "sora-phone-qwen",
    }
    assert calls == [
        ("shared", {"host": "http://127.0.0.1:43123/v1", "api_key": "phone-secret"}),
        ("chat", {"model": "sora-phone-qwen"}),
        ("memory", {"model": "sora-phone-qwen"}),
    ]


@pytest.mark.parametrize("host", [
    "https://example.com/v1",
    "http://192.168.1.2:43123/v1",
    "http://127.0.0.1/not-a-port",
])
def test_phone_local_provider_rejects_non_phone_loopback_hosts(host):
    runtime = _runtime_module()
    with pytest.raises(RuntimeError, match="authenticated loopback"):
        runtime.configure_phone_local_provider(json.dumps({
            "host": host,
            "api_key": "phone-secret",
            "model": "sora-phone-qwen",
        }))
