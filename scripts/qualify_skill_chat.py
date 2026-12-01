"""Qualify explicit skill chat against real isolated backends without model inference."""
import argparse
import json
from pathlib import Path
import tempfile
from uuid import uuid4

from qualify_memory_sync import Backend


def qualify():
    with tempfile.TemporaryDirectory(prefix="sora-skill-chat-") as temporary:
        backend = Backend(Path(temporary) / "owner")
        try:
            backend.start()
            proposal = backend.request("POST", "/api/skill-proposals", {"schema_version": 1,
                "skill_id": "packing", "name": "Packing note", "description": "Save my supplied packing list",
                "capability": "notes.checklist", "settings": {"title": "Packing"}})
            def chat(text):
                return backend.request("POST", "/api/chat", {"text": text})
            assert chat("/skill list")["proposals"][0]["skill_id"] == "packing"
            assert chat("/skill preview packing 1")["preview"]["side_effects"] == ["personal_note.create"]
            invocation = str(uuid4())
            command = f"/skill run packing 1 {proposal['digest']} {invocation}\nTea\nCharger\n"
            try:
                chat(command)
            except RuntimeError as error:
                assert "HTTP 409" in str(error)
            else:
                raise AssertionError("Pending skill executed")
            assert backend.request("GET", "/api/notes")["notes"] == []
            backend.request("POST", "/api/skill-proposals/packing/1/approve", {"digest": proposal["digest"], "confirm": True})
            first = chat(command)
            assert first["kind"] == "skill_command" and first["execution"]["outcome"] == "created"
            identity = first["execution"]["note_id"]
            assert backend.request("GET", "/api/chat/history") == []
            backend.stop()
            backend.start()
            repeated = chat(command)
            assert repeated["execution"]["note_id"] == identity and repeated["execution"]["replayed"] is True
            assert len(backend.request("GET", "/api/notes")["notes"]) == 1
            backend.request("PUT", "/api/skill-proposals/packing/control", {"mode": "disabled", "revision": 0, "confirm": True})
            assert chat("/skill read packing 1")["control"]["mode"] == "disabled"
            try:
                chat(command)
            except RuntimeError as error:
                assert "HTTP 409" in str(error)
            else:
                raise AssertionError("Disabled skill executed from chat")
            return {"ok": True, "real_http_chat": True, "pending_skill_blocked": True,
                    "reviewed_note_created": True, "chat_retry_after_restart_has_no_duplicate": True,
                    "disabled_skill_blocked": True, "model_configuration_required": False,
                    "chat_history_polluted": False, "production_data_touched": False}
        finally:
            backend.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    text = json.dumps(qualify(), indent=2) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
