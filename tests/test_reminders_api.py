from datetime import datetime, timedelta, timezone
from io import BytesIO

import pytest
from werkzeug.test import Client
from werkzeug.wrappers import Response

import auth
import reminders
from scripts.serve_private_pairing import wifi_app
from test_shared_memory_backend import bearer, shared_backend, sign_in  # noqa: F401


@pytest.fixture
def setup(shared_backend, monkeypatch):
    clock = [datetime(2026, 11, 30, 12, tzinfo=timezone.utc)]
    monkeypatch.setattr(reminders, "utc_now", lambda: clock[0])
    client = shared_backend.test_client()
    account = auth.get_or_create_local_single_device_user()
    return client, bearer(account), clock


PAYLOAD = {"title": "Tea break", "local_time": "2026-11-30 18:01", "timezone": "Asia/Dhaka"}


def test_account_isolation_and_private_responses(shared_backend, setup):
    client, owner, clock = setup
    guest = bearer(sign_in(client, auth.generate_invitation_codes(1)[0]))
    response = client.post("/api/reminders", headers=owner, json=PAYLOAD)
    assert response.status_code == 201 and response.cache_control.no_store
    row = response.json
    url = "/api/reminders/" + row["id"]
    assert client.get(url, headers=owner).json == row
    assert client.get(url, headers=guest).status_code == 404
    assert client.get("/api/reminders", headers=guest).json["reminders"] == []
    assert client.put(url, headers=guest, json={**PAYLOAD, "revision": 1}).status_code == 404
    assert client.post(url + "/cancel", headers=guest, json={"revision": 1}).status_code == 404
    assert client.get("/api/reminders").status_code == 401
    assert client.post("/api/reminders/deliveries/claim", headers=guest, json={}).json == {"deliveries": []}


@pytest.mark.parametrize("request_args,status", [
    ({"json": []}, 400), ({"json": {**PAYLOAD, "due_at": "invented"}}, 400),
    ({"json": {**PAYLOAD, "timezone": ""}}, 400),
    ({"data": "broken", "content_type": "application/json"}, 400),
    ({"data": "x" * 16385, "content_type": "application/json"}, 413),
    ({"data": "text", "content_type": "text/plain"}, 415),
])
def test_invalid_requests_do_not_create_reminders(setup, request_args, status):
    client, owner, clock = setup
    assert client.post("/api/reminders", headers=owner, **request_args).status_code == status
    assert client.get("/api/reminders", headers=owner).json["reminders"] == []


def test_revision_checked_edit_and_cancel(setup):
    client, owner, clock = setup
    row = client.post("/api/reminders", headers=owner, json=PAYLOAD).json
    url = "/api/reminders/" + row["id"]
    edited = client.put(url, headers=owner, json={**PAYLOAD, "title": "New", "revision": 1})
    assert edited.status_code == 200 and edited.json["revision"] == 2
    assert client.put(url, headers=owner, json={**PAYLOAD, "revision": 1}).status_code == 409
    assert client.post(url + "/cancel", headers=owner, json={"revision": True}).status_code == 400
    assert client.post(url + "/cancel", headers=owner, json={"revision": 1}).status_code == 409
    assert client.post(url + "/cancel", headers=owner, json={"revision": 2}).json["state"] == "cancelled"
    clock[0] += timedelta(days=1)
    assert client.post("/api/reminders/deliveries/claim", headers=owner, json={}).json["deliveries"] == []


def test_real_commitment_completion_suppresses_linked_reminder(setup):
    client, owner, clock = setup
    made = client.post("/api/commitments", headers=owner, json={"title": "Finish report", "deadline": "2026-12-01"})
    assert made.status_code == 200
    [commitment] = client.get("/api/commitments", headers=owner).json["items"]
    row = client.post("/api/reminders", headers=owner, json={**PAYLOAD, "commitment_id": commitment["id"]}).json
    finished = client.put("/api/commitments/" + commitment["id"], headers=owner, json={"action": "complete"})
    assert finished.status_code == 200
    clock[0] += timedelta(minutes=2)
    assert client.post("/api/reminders/deliveries/claim", headers=owner, json={}).json["deliveries"] == []
    assert client.get("/api/reminders/" + row["id"], headers=owner).json["state"] == "cancelled"


def test_paired_phone_claim_lease_cannot_be_acked_by_another_consumer_and_revocation_stops_access(shared_backend, setup, monkeypatch):
    monkeypatch.setenv("SORA_LOCAL_PAIRING", "1")
    client, owner, clock = setup
    phone = Client(wifi_app(shared_backend), Response)
    wifi = {"base_url": "https://192.168.1.2", "environ_overrides": {"REMOTE_ADDR": "192.168.1.3"}}
    code = client.post("/api/pairing/code", headers=owner).json["code"]
    credential = phone.post("/api/pairing/redeem", json={"code": code}, **wifi).json
    paired = bearer(credential)
    response = phone.post("/api/reminders", headers=paired, json=PAYLOAD, **wifi)
    assert response.status_code == 201
    row = response.json
    assert phone.get("/api/reminders", headers=owner, **wifi).status_code == 401
    clock[0] += timedelta(minutes=2)
    delivery_response = phone.post("/api/reminders/deliveries/claim", headers=paired, json={}, **wifi)
    assert delivery_response.cache_control.no_store
    [delivery] = delivery_response.json["deliveries"]
    ack = {key: delivery[key] for key in ("delivery_id", "lease_token")}
    url = "/api/reminders/" + row["id"] + "/ack"
    assert client.post(url, headers=owner, json=ack).status_code == 409
    assert phone.post(url, headers=paired, json=ack, **wifi).json["state"] == "delivered"
    assert phone.post(url, headers=paired, json=ack, **wifi).json["state"] == "delivered"
    assert "lease_token" not in str(client.get("/api/reminders", headers=owner).json)
    assert client.delete("/api/pairing/devices/" + credential["device_id"], headers=owner).status_code == 204
    assert phone.post("/api/reminders/deliveries/claim", headers=paired, json={}, **wifi).status_code == 401


def test_natural_reminder_uses_account_timezone_and_never_enters_llm(setup, monkeypatch):
    import core
    client, owner, clock = setup
    def fail(*args, **kwargs):
        raise AssertionError("Explicit reminder reached the model")
    monkeypatch.setattr(core, "receive_chat_message", fail)
    monkeypatch.setattr(core, "chat_with_companion", fail)
    def chat(text):
        return client.post("/api/chat", headers=owner, json={"text": text})
    assert chat("Remind me tomorrow at 9 AM to drink water").status_code == 400
    assert chat("/reminder timezone Asia/Dhaka").status_code == 200
    result = chat("Remind me tomorrow at 9 AM to drink water")
    assert result.status_code == 200 and result.json["kind"] == "reminder_command"
    row = result.json["reminder"]
    assert row["due_at"] == "2026-12-01T03:00:00+00:00" and row["title"] == "drink water"
    assert chat("Remind me tomorrow at 9 to drink water").status_code == 400
    assert chat("Remind me tomorrow at 13 PM to drink water").status_code == 400
    assert chat("/reminder list").json["reminders"] == [row]
    assert chat(f"/reminder read {row['id']}").json["reminder"] == row
    assert chat(f"/reminder edit {row['id']} 1 Asia/Dhaka 2026-12-02 09:00 | Bring tea").json["reminder"]["revision"] == 2
    assert chat(f"/reminder cancel {row['id']} 1").status_code == 409
    assert chat(f"/reminder cancel {row['id']} 2").json["reminder"]["state"] == "cancelled"
    assert client.get("/api/chat/history", headers=owner).json == []


def test_commands_reject_attachments_and_remote_forwarding_but_other_chat_is_preserved(setup, monkeypatch):
    import app
    import core
    client, owner, clock = setup
    text = "/reminder add Asia/Dhaka 2026-12-01 09:00 | Tea"
    response = client.post("/api/chat", headers=owner, data={"text": text, "image": (BytesIO(b"x"), "x.png")})
    assert response.status_code == 400 and response.json["kind"] == "reminder_command"
    monkeypatch.setattr(core, "receive_chat_message", lambda text, **kwargs: {"text": text})
    normal = "What does /reminder list do?"
    assert client.post("/api/chat", headers=owner, json={"text": normal}).json == {"text": normal}
    recall = "Remind me what my favorite color is"
    assert client.post("/api/chat", headers=owner, json={"text": recall}).json == {"text": recall}
    monkeypatch.setattr(app, "_is_client_mode", True)
    monkeypatch.setattr(app, "_client_mode_config", {"mode": "remote"})
    def fail(*args, **kwargs):
        raise AssertionError("Reminder was forwarded")
    monkeypatch.setattr(app, "_forward_chat_to_vps", fail)
    assert client.post("/api/chat", headers=owner, json={"text": text}).status_code == 400


def test_agent_tool_uses_same_store_and_handles_missing_fields(setup, shared_backend):
    from flask import g
    from tools.manage_reminders import ManageRemindersTool
    client, owner, clock = setup
    account = auth.get_or_create_local_single_device_user()
    tool = ManageRemindersTool()
    with shared_backend.test_request_context():
        g.user_id, g.user_data_dir = account["user_id"], auth.get_user_data_dir(account["user_id"])
        row = tool.execute({"action": "create", **PAYLOAD})["result"]
        assert tool.execute({"action": "read", "id": row["id"]})["result"] == row
        assert tool.execute({"action": "create"})["status"] == "error"
        assert tool.execute({"action": "cancel", "id": row["id"], "revision": 1})["result"]["state"] == "cancelled"
    assert client.get("/api/reminders/" + row["id"], headers=owner).json["state"] == "cancelled"


def test_relative_dates_follow_user_day_and_timezone_changes_do_not_retime_existing_records(setup):
    client, owner, clock = setup
    clock[0] = datetime(2026, 11, 30, 20, tzinfo=timezone.utc)  # Dec 1, 02:00 in Dhaka.
    def chat(text):
        return client.post("/api/chat", headers=owner, json={"text": text})
    assert chat("/reminder timezone Asia/Dhaka").status_code == 200
    row = chat("Remind me today at 9 AM to drink water").json["reminder"]
    assert row["due_at"] == "2026-12-01T03:00:00+00:00"
    assert chat("/reminder timezone America/New_York").status_code == 200
    assert client.get("/api/reminders/" + row["id"], headers=owner).json == row
    assert chat("Remind me today at 9 AM to drink water").status_code == 400  # Already past in New York.


def test_storage_errors_are_redacted_and_tool_requires_account_context(setup, monkeypatch):
    import sqlite3
    import reminders_api
    from tools.manage_reminders import ManageRemindersTool
    client, owner, clock = setup
    assert ManageRemindersTool().execute({"action": "list"})["status"] == "error"
    def unavailable():
        raise sqlite3.OperationalError("private database path")
    monkeypatch.setattr(reminders_api, "store", unavailable)
    response = client.get("/api/reminders", headers=owner)
    assert response.status_code == 503 and "private database path" not in response.get_data(as_text=True)


def test_next_wake_is_account_bound_time_only_and_no_store(shared_backend,setup):
    client,owner,clock=setup
    guest=bearer(sign_in(client,auth.generate_invitation_codes(1)[0]))
    row=client.post("/api/reminders",headers=owner,json=PAYLOAD).json
    response=client.get("/api/reminders/next-wake",headers=owner)
    assert response.status_code==200 and response.cache_control.no_store
    assert response.json=={"wake_at":row["due_at"]}
    assert client.get("/api/reminders/next-wake",headers=guest).json=={"wake_at":None}
    assert client.get("/api/reminders/next-wake").status_code==401
