"""One-shot reminder actions for the existing chat tool registry."""
from werkzeug.exceptions import HTTPException

from tools.base import BaseTool


class ManageRemindersTool(BaseTool):
    name = "manage_reminders"
    description = ("Create, list, read, edit or cancel an explicitly requested one-shot reminder. "
                   "Use an explicit IANA timezone and local YYYY-MM-DD HH:MM time; ask if unclear. "
                   "Never claim a phone notification was sent. Optional commitment_id links an existing unfinished task. "
                   "Read/list before editing or cancelling; use its exact ID and revision. "
                   "This saves a schedule; phone notification integration is separate.")
    tags = {"write"}
    input_schema = {
        "type": "object", "additionalProperties": False,
        "properties": {
            "action": {"type": "string", "enum": ["create", "list", "read", "edit", "cancel"]},
            "id": {"type": "string"}, "revision": {"type": "integer"},
            "title": {"type": "string"}, "local_time": {"type": "string"},
            "timezone": {"type": "string"}, "fold": {"type": "integer", "enum": [0, 1]},
            "commitment_id": {"type": "string"}, "offset": {"type": "integer"},
        }, "required": ["action"],
    }

    def execute(self, args):
        import reminders_api
        from reminders import ReminderError
        import sqlite3
        try:
            if not isinstance(args, dict):
                raise ReminderError("Use an object with a reminder action")
            store = reminders_api.store()
            action = args.get("action")
            if action == "create":
                value = store.create(*reminders_api.schedule_fields(args), fold=args.get("fold"), commitment_id=args.get("commitment_id"))
            elif action == "list":
                value = store.list(args.get("offset", 0))
            elif action == "read":
                value = store.read(args.get("id"))
            elif action == "edit":
                value = store.edit(args.get("id"), args.get("revision"), *reminders_api.schedule_fields(args), fold=args.get("fold"))
            elif action == "cancel":
                value = store.cancel(args.get("id"), args.get("revision"))
            else:
                raise ReminderError("Choose a supported reminder action")
            return {"status": "ok", "result": value, "delivery": "pending consumer integration"}
        except ReminderError as error:
            return {"status": "error", "message": str(error), "code": error.status}
        except HTTPException:
            return {"status": "error", "message": "Use an authenticated account context"}
        except sqlite3.Error:
            return {"status": "error", "message": "Reminder storage is unavailable; retry when ready"}
