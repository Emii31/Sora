from unittest.mock import Mock

import app
import auth
import core
from test_shared_memory_backend import bearer, shared_backend  # noqa: F401


def test_completed_turn_is_explicit_and_limited_to_android_local_chat(shared_backend, monkeypatch):
    client = shared_backend.test_client()
    headers = bearer(auth.get_or_create_local_single_device_user())
    receive = Mock(return_value={"status": "received", "msg_id": "test"})
    monkeypatch.setattr(core, "receive_chat_message", receive)
    assert client.post("/api/chat", headers=headers, json={"text": "Hi", "turn_complete": True}).status_code == 400

    monkeypatch.setenv("MIRU_ANDROID", "1")
    monkeypatch.setattr(app, "_is_client_mode", True)
    monkeypatch.setattr(app, "_client_mode_config", {"mode": "local", "local_only": True})
    for body in ({"text": "Hi", "turn_complete": "true"}, {"text": "Hi", "turn_complete": True, "sync": True}):
        assert client.post("/api/chat", headers=headers, json=body).status_code == 400
    receive.assert_not_called()
    assert client.post("/api/chat", headers=headers, json={"text": "Hi", "turn_complete": True}).status_code == 200
    receive.assert_called_once_with("Hi", device_id="", turn_complete=True)
    assert client.post("/api/chat", headers=headers, json={"text": "Hi"}).status_code == 200
    receive.assert_called_with("Hi", image=None, device_id="")


def test_spoken_copy_requires_an_explicit_local_completed_turn(shared_backend, monkeypatch):
    client = shared_backend.test_client()
    headers = bearer(auth.get_or_create_local_single_device_user())
    receive = Mock(return_value={"status": "received", "msg_id": "test"})
    monkeypatch.setattr(core, "receive_chat_message", receive)
    spoken = {"text": "Hi", "turn_complete": True, "voice_reply": True}
    assert client.post("/api/chat", headers=headers, json=spoken).status_code == 400

    monkeypatch.setenv("MIRU_ANDROID", "1")
    monkeypatch.setattr(app, "_is_client_mode", True)
    monkeypatch.setattr(app, "_client_mode_config", {"mode": "local", "local_only": True})
    for body in ({**spoken, "turn_complete": False}, {**spoken, "voice_reply": "true"},
                 {**spoken, "sync": True}):
        assert client.post("/api/chat", headers=headers, json=body).status_code == 400
    receive.assert_not_called()
    assert client.post("/api/chat", headers=headers, json=spoken).status_code == 200
    receive.assert_called_once_with("Hi", device_id="", turn_complete=True, voice_reply=True)


def test_spoken_batch_cannot_fall_back_to_full_agent(monkeypatch):
    policy = Mock(return_value={"mode": "v4_pro"})
    build_context = Mock()
    deliver = Mock()
    monkeypatch.setattr(core, "_resolve_chat_agent_policy", policy)
    monkeypatch.setattr(core, "_build_chat_context", build_context)
    monkeypatch.setattr(core, "call_chat_agent", Mock())
    monkeypatch.setattr(core, "_csm_set_thread_context", Mock())
    monkeypatch.setattr(core, "_csm_typing", {})
    monkeypatch.setattr(core, "_csm_try_deliver", deliver)
    monkeypatch.setattr("sse.broadcast", Mock())
    core._csm_do_full_reply([{"id": "voice", "text": "Hello", "_voice_reply": True}], "synthetic")
    build_context.assert_not_called()
    core.call_chat_agent.assert_not_called()
    assert deliver.call_args.args[0]["id"] == "voice_reply"


def test_phone_voice_warmup_requires_native_local_account(shared_backend, monkeypatch):
    client = shared_backend.test_client()
    account = auth.get_or_create_local_single_device_user()
    headers = bearer(account)
    warm = Mock(return_value=True)
    monkeypatch.setattr(core, "warm_up_phone_voice_chat", warm)
    path = "/api/client/voice/warmup"
    assert client.post(path, headers=headers).status_code == 403

    monkeypatch.setenv("MIRU_ANDROID", "1")
    monkeypatch.setenv("MIRU_ANDROID_CLIENT_SECRET", "test-native")
    monkeypatch.setattr(app, "_is_client_mode", True)
    monkeypatch.setattr(app, "_client_mode_config", {"mode": "local"})
    assert client.post(path, headers=headers).status_code == 403
    native = {"X-Miru-Client-Secret": "test-native"}
    assert client.post(path, headers=native).status_code == 401
    assert client.post(path, headers={**headers, **native},
                       environ_overrides={"REMOTE_ADDR": "192.0.2.10"}).status_code == 403
    warm.assert_not_called()

    assert client.post(path, headers={**headers, **native}).get_json() == {"ok": True}
    warm.assert_called_once_with(account["user_id"], auth.get_user_data_dir(account["user_id"]))
    assert client.get("/api/chat/history", headers=headers).get_json() == []


def test_warmup_uses_voice_context_only_when_chat_is_idle(monkeypatch):
    monkeypatch.setattr(core, "_resolve_chat_agent_policy", lambda: {"mode": "reactive_fast"})
    monkeypatch.setattr(core, "_csm_state", {"u_probe": "GENERATING"})
    blocks = {"human": "Likes tea"}
    build = Mock(return_value=[{"role": "system", "content": "prompt"}])
    send = Mock()
    write = Mock()
    history = [{"role": "user", "text": "Friday works."}]
    monkeypatch.setattr(core.storage, "get_chat_history", lambda limit: history)
    monkeypatch.setattr(core.storage, "append_chat_message", write)
    monkeypatch.setattr(core, "_fast_local_core_blocks", lambda *_: blocks)
    monkeypatch.setattr(core, "build_fast_local_chat_messages", build)
    monkeypatch.setattr(core, "call_fast_local_chat", send)
    assert not core.warm_up_phone_voice_chat("u_probe", "synthetic")
    send.assert_not_called()
    core._csm_state.clear()
    assert core.warm_up_phone_voice_chat("u_probe", "synthetic")
    build.assert_called_once_with(history, "Hello.", core_blocks=blocks, voice=True)
    send.assert_called_once_with(build.return_value, warmup=True)
    write.assert_not_called()


def test_completed_turn_flushes_pending_batch_and_invalidates_old_timer(monkeypatch):
    user_id = "test-user"
    old_timer = Mock()
    pending = [{"text": "First"}]
    start = Mock()
    monkeypatch.setattr(core, "_csm_pending", {user_id: pending})
    monkeypatch.setattr(core, "_csm_state", {user_id: "COLLECTING"})
    monkeypatch.setattr(core, "_csm_quiet_timer", {user_id: old_timer})
    monkeypatch.setattr(core, "_csm_last_msg_time", {user_id: core._time.time()})
    monkeypatch.setattr(core.threading, "Thread", start)
    pending.append({"text": "Complete", "_turn_complete": True})
    with core._csm_lock:
        core._csm_start_next_cycle(user_id)
    old_timer.cancel.assert_called_once()
    assert core._csm_state[user_id] == "GENERATING"
    assert not pending
    start.assert_called_once_with(target=core._csm_process_batch,
                                  args=([{"text": "First"}, {"text": "Complete", "_turn_complete": True}], user_id),
                                  daemon=True)

    replacement = Mock()
    core._csm_state[user_id] = "COLLECTING"
    core._csm_quiet_timer[user_id] = replacement
    pending.append({"text": "New"})
    monkeypatch.setattr(core.threading, "current_thread", lambda: old_timer)
    core._csm_on_quiet(user_id)
    assert pending == [{"text": "New"}]
    assert core._csm_quiet_timer[user_id] is replacement
    start.assert_called_once()


def test_normal_message_after_completed_turn_keeps_batch_wait(monkeypatch):
    user_id = "test-user"
    timer = Mock()
    monkeypatch.setattr(core, "_csm_state", {user_id: "GENERATING"})
    monkeypatch.setattr(core, "_csm_pending", {user_id: [{"_turn_complete": True}, {"text": "New"}]})
    monkeypatch.setattr(core, "_csm_last_msg_time", {user_id: core._time.time()})
    monkeypatch.setattr(core, "_csm_start_quiet_timer", timer)
    with core._csm_lock:
        core._csm_start_next_cycle(user_id)
    assert core._csm_state[user_id] == "COLLECTING"
    timer.assert_called_once_with(user_id)
