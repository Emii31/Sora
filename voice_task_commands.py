"""Adapt explicit task results to the existing completed-phone-voice protocol."""
from uuid import uuid4

from flask import current_app, jsonify

import storage
import user_settings


def completed_task_reply(text, handler, *, has_attachment, remote_launcher):
    """Execute once, then persist the exact spoken result without model inference.

    The task's own store and chat history are separate transactions. Never retry
    execution if saving its spoken acknowledgement fails.
    """
    response = current_app.make_response(handler(
        text, has_attachment=has_attachment, remote_launcher=remote_launcher))
    if response.status_code in (401, 403):
        return response
    payload = response.get_json(silent=True)
    if not isinstance(payload, dict):
        return response
    reply = payload.get("reply") if response.status_code < 400 else payload.get("error")
    if not isinstance(reply, str) or not reply.strip():
        return response
    turn_id = "voice_task_" + uuid4().hex
    try:
        storage.append_voice_exchange(turn_id, text, reply,
                                      user_settings.user_now().strftime("%Y-%m-%d %H:%M:%S"))
    except (OSError, ValueError):
        return jsonify({"error": "The task result could not be saved to conversation. Review your tasks before trying again."}), 503
    # HTTP 200 acknowledges a completed spoken exchange, not successful task work.
    # Retain the task status and payload so failures cannot masquerade as success.
    result = jsonify({**payload, "msg_id": turn_id, "reply": reply,
                      "task_status": response.status_code, "voice_task": True})
    result.headers["Cache-Control"] = "no-store"
    return result
