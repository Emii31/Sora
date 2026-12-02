"""Explicit chat commands for the authenticated personal notes store."""

from uuid import UUID

from flask import abort, jsonify
from werkzeug.exceptions import HTTPException

import notes_api


HELP = ("Use /note add TITLE followed by a new line and the note text, /note list [OFFSET], "
        "/note read ID, /note edit ID REVISION TITLE followed by a new line and the new text, "
        "or /note delete ID REVISION.")


def is_note_command(text):
    return text.split(maxsplit=1)[:1] == ["/note"]


def _note_id(value):
    try:
        return str(UUID(value))
    except ValueError:
        abort(400, description="Use a note ID from /note list.")


def _execute(text):
    header, separator, content = text.lstrip().partition("\n")
    words = header.split(maxsplit=2)
    if len(words) == 1 and not content.strip():
        return {"reply": HELP}
    if len(words) < 2:
        abort(400, description=HELP)
    command = words[1]
    arguments = words[2] if len(words) == 3 else ""
    if command == "add" and separator:
        note = notes_api.create_personal_note(arguments, content)
        return {"reply": f"Saved “{note['title']}”.", "note": note}
    if command == "edit" and separator:
        fields = arguments.split(maxsplit=2)
        if len(fields) == 3:
            note_id, revision, title = fields
            note = notes_api.edit_personal_note(_note_id(note_id), notes_api.parse_revision(revision), title, content)
            return {"reply": f"Updated “{note['title']}”.", "note": note}
    if content.strip() or command in {"add", "edit"}:
        abort(400, description=HELP)
    if command == "read-title" and arguments:
        note = notes_api.get_personal_note_by_title(arguments)
        return {"reply": f"{note['title']}\n\n{note['content']}", "note": note}
    fields = arguments.split()
    if command == "list" and len(fields) <= 1:
        page = notes_api.get_personal_notes(fields[0] if fields else "0")
        reply = "No notes on this page." if not page["notes"] else "\n".join(
            f"{note['title']} ({note['id']})" for note in page["notes"]
        )
        return {"reply": reply, **page}
    if command == "read" and len(fields) == 1:
        note = notes_api.get_personal_note(_note_id(fields[0]))
        return {"reply": f"{note['title']} (revision {note['revision']})\n\n{note['content']}", "note": note}
    if command == "delete" and len(fields) == 2:
        note_id = _note_id(fields[0])
        notes_api.remove_personal_note(note_id, notes_api.parse_revision(fields[1]))
        return {"reply": "Deleted the note.", "note_id": note_id}
    abort(400, description=HELP)


def note_chat_response(text, *, has_attachment, remote_launcher):
    try:
        if remote_launcher:
            abort(400, description="Note commands are available on the laptop backend and paired phone.")
        notes_api.require_account_bearer()
        if has_attachment:
            abort(400, description="Send note commands without an attachment.")
        result = _execute(text)
    except HTTPException as error:
        message = "Note not found." if error.code == 404 else error.description
        return jsonify({"kind": "note_command", "error": message}), error.code
    return jsonify({"kind": "note_command", **result})
