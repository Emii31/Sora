"""Real authenticated command routes matched to the installed bridge protocol."""
from unittest.mock import Mock

import pytest
import app
import auth
import core
import storage
from test_shared_memory_backend import bearer, shared_backend  # noqa: F401


@pytest.fixture
def phone(shared_backend, monkeypatch):
    monkeypatch.setenv("MIRU_ANDROID", "1")
    monkeypatch.setattr(app, "_is_client_mode", True)
    monkeypatch.setattr(app, "_client_mode_config", {"mode": "local", "local_only": True})
    monkeypatch.setattr(core, "receive_chat_message", Mock(side_effect=AssertionError("Task reached model")))
    return shared_backend.test_client(), bearer(auth.get_or_create_local_single_device_user())


def voice(client, headers, text):
    return client.post("/api/chat", headers=headers,
                       json={"text": text, "turn_complete": True, "voice_reply": True})


def saved_reply(client, headers, response):
    assert response.status_code == 200
    result = response.json
    assert result["voice_task"] is True
    assert response.cache_control.no_store is True
    history = client.get("/api/chat/history", headers=headers).json
    # Exactly what the unchanged native bridge polls for.
    matches = [m for m in history if m["id"] == result["msg_id"] + "_reply" and m["role"] == "assistant"]
    assert len(matches) == 1 and matches[0]["text"] == result["reply"]
    return result, history


def test_voice_note_result_is_saved_for_unchanged_bridge(phone):
    client, headers = phone
    text = "/note add Tea\n  Remember green tea.\nচা\n"
    result, history = saved_reply(client, headers, voice(client, headers, text))
    assert result["kind"] == "note_command" and result["task_status"] == 200
    assert result["note"]["content"] == "  Remember green tea.\nচা\n"
    assert history[-2]["text"] == text and len(history) == 2
    assert client.get("/api/notes", headers=headers).json["notes"][0]["title"] == "Tea"
    result, history = saved_reply(client, headers, voice(client, headers, "/note read " + result["note"]["id"]))
    assert "চা" in result["reply"] and len(history) == 4


def test_voice_reminder_uses_real_store_and_reports_missing_timezone(phone):
    client, headers = phone
    result, _ = saved_reply(client, headers, voice(client, headers, "Remind me tomorrow at 9 AM to drink tea"))
    assert result["task_status"] == 400 and result["error"] == result["reply"]
    assert "timezone" in result["reply"]
    assert client.get("/api/reminders", headers=headers).json["reminders"] == []
    result, _ = saved_reply(client, headers, voice(client, headers, "/reminder timezone Asia/Dhaka"))
    assert result["task_status"] == 200
    result, _ = saved_reply(client, headers, voice(client, headers, "Remind me tomorrow at 9 AM to drink tea"))
    assert result["task_status"] == 200 and result["reminder"]["timezone"] == "Asia/Dhaka"
    assert result["reminder"]["title"] == "drink tea"
    assert len(client.get("/api/reminders", headers=headers).json["reminders"]) == 1


def test_failed_task_is_spoken_as_error_without_claiming_success(phone):
    client, headers = phone
    result, _ = saved_reply(client, headers, voice(client, headers, "/note add Missing body"))
    assert result["task_status"] == 400 and result["error"] == result["task_reply"]
    assert result["spoken_preview"] is True and result["reply"].startswith("I couldn't complete that task.")
    assert client.get("/api/notes", headers=headers).json["notes"] == []


def test_typed_commands_keep_original_status_schema_and_empty_history(phone):
    client, headers = phone
    for text, expected in [("/note add Empty", 400), ("/note list", 200), ("/reminder list", 200)]:
        r = client.post("/api/chat", headers=headers, json={"text": text})
        assert r.status_code == expected and "msg_id" not in r.json and "voice_task" not in r.json
    assert client.get("/api/chat/history", headers=headers).json == []


def test_other_account_cannot_read_voice_task_or_note(phone):
    client, headers = phone
    result, _ = saved_reply(client, headers, voice(client, headers, "/note add Private\nOnly mine"))
    other = bearer(auth.login_with_code(auth.generate_invitation_codes(1)[0]))
    assert client.get("/api/chat/history", headers=other).json == []
    assert client.get("/api/notes/" + result["note"]["id"], headers=other).status_code == 404
    assert voice(client, {}, "/note list").status_code == 401


def test_history_failure_never_reexecutes_or_claims_task_was_undone(phone, monkeypatch):
    client, headers = phone
    write = Mock(side_effect=OSError("Synthetic storage failure"))
    monkeypatch.setattr(storage, "append_voice_exchange", write)
    result = voice(client, headers, "/note add One task\nExactly once here")
    assert result.status_code == 503 and "Review your tasks" in result.json["error"]
    assert "msg_id" not in result.json and write.call_count == 1
    assert len(client.get("/api/notes", headers=headers).json["notes"]) == 1


def test_forbidden_task_response_stays_forbidden_without_history(phone, monkeypatch):
    client, headers = phone
    monkeypatch.setattr("notes_chat.note_chat_response", lambda *a, **k: ({"error": "Denied"}, 403))
    result = voice(client, headers, "/note list")
    assert result.status_code == 403 and result.json == {"error": "Denied"}
    assert client.get("/api/chat/history", headers=headers).json == []


def test_desktop_or_remote_completed_task_refused_before_execution(phone, monkeypatch):
    client, headers = phone
    monkeypatch.delenv("MIRU_ANDROID")
    assert voice(client, headers, "/note add Never\nNo task").status_code == 400
    monkeypatch.setenv("MIRU_ANDROID", "1")
    assert client.post("/api/chat", headers=headers, environ_overrides={"REMOTE_ADDR": "192.0.2.20"},
                       json={"text": "/note list", "turn_complete": True, "voice_reply": True}).status_code == 400
    assert client.get("/api/notes", headers=headers).json["notes"] == []
