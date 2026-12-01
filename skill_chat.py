"""Explicit local-owner skill commands and bounded optional model drafting."""
import re
import sqlite3

from flask import abort, jsonify
from werkzeug.exceptions import HTTPException

import skill_proposals
import skill_proposals_api
import storage

HELP = ("Use /skill list [OFFSET], /skill read ID VERSION, /skill preview ID VERSION, "
        "or /skill run ID VERSION REVIEWED_DIGEST [REQUEST_UUID] followed by a new line and the input text. "
        "Note-writing skills require a request UUID; reuse it only for an identical retry. "
        "Approval and control changes use the owner review interface.")
HELP += " To draft for review: /skill draft CAPABILITY followed by a new line and a short request."


def is_skill_command(text):
    return text.split(maxsplit=1)[:1] == ["/skill"]


def execute(text):
    if len(text.encode("utf-8")) > 65536:
        abort(413, description="Skill command is too large.")
    header, separator, content = text.lstrip().partition("\n")
    words = header.split()
    if words == ["/skill"] and not content.strip():
        return {"reply": HELP}
    if len(words) < 2:
        abort(400, description=HELP)
    action, args = words[1], words[2:]
    directory = storage.get_data_dir()
    if action == "draft":
        import skill_draft
        if len(args) != 1 or not separator:
            abort(400, description="Use /skill draft text.checklist or notes.checklist, then a new line and your request.")
        try:
            return skill_draft.draft_pending(args[0], content)
        except skill_draft.DraftUnavailable as error:
            abort(503, description=str(error))
        except skill_draft.DraftInvalid as error:
            abort(502, description=str(error))
        except ValueError as error:
            abort(400, description=str(error))
    if action == "list" and len(args) <= 1 and not content.strip():
        offset = args[0] if args else "0"
        if not offset.isascii() or not offset.isdecimal() or len(offset) > 9:
            abort(400, description="Use a nonnegative numeric offset.")
        page = skill_proposals.list_proposals(directory, int(offset))
        reply = "No skill proposals on this page." if not page["proposals"] else "\n".join(
            f"{row['name']} — {row['skill_id']} version {row['version']}; {row['status']}; {row['capability']}"
            for row in page["proposals"])
        return {"reply": reply, **page}
    if not args or not re.fullmatch(r"[a-z][a-z0-9-]{0,47}", args[0]):
        abort(400, description="Use a skill ID from /skill list.")
    if len(args) < 2:
        abort(400, description=HELP)
    identity, version_text = args[:2]
    version = skill_proposals_api._version_number(version_text)
    if action == "read" and len(args) == 2 and not content.strip():
        proposal = skill_proposals.read_proposal(directory, identity, version)
        if proposal is None:
            abort(404)
        control = skill_proposals.read_skill_control(directory, identity)
        return {"reply": f"{proposal['name']} — version {version}; approval {proposal['status']}; "
                         f"execution control {control['mode']}.\n{proposal['description']}",
                "proposal": proposal, "control": control}
    if action == "preview" and len(args) == 2 and not content.strip():
        preview = skill_proposals_api.preview_reviewed_skill(identity, version)
        effect = "Would create a personal note; no note was saved." if preview["side_effects"] else "No side effects."
        return {"reply": f"Synthetic preview: {effect}\n\n{preview['markdown']}", "preview": preview}
    if action == "run" and len(args) in (3, 4) and separator:
        body = {"digest": args[2], "text": content}
        if len(args) == 4:
            body["request_id"] = args[3]
        result = skill_proposals_api.execute_reviewed_skill(identity, version, body)
        if "note_id" in result:
            if result["outcome"] == "note_deleted":
                reply = "The original note was deleted. This retry did not create another note."
            elif result["replayed"]:
                reply = f"This request already saved note {result['note_id']}; no duplicate or overwrite."
            else:
                reply = f"Saved “{result['note']['title']}” as a personal note."
        else:
            reply = result["markdown"]
        return {"reply": reply, "execution": result}
    abort(400, description=HELP)


def skill_chat_response(text, *, has_attachment, remote_launcher):
    try:
        # Chat accepts paired credentials, but skill authority must not inherit them.
        skill_proposals_api.require_laptop_owner()
        if remote_launcher or has_attachment:
            abort(400, description="Use skill commands on the local owner backend without attachments.")
        result = execute(text)
    except HTTPException as error:
        message = "Skill proposal not found." if error.code == 404 else error.description
        return jsonify({"kind": "skill_command", "error": message}), error.code
    except UnicodeError:
        return jsonify({"kind": "skill_command", "error": "Use valid Unicode command text."}), 400
    except sqlite3.Error:
        return jsonify({"kind": "skill_command", "error": "Skill storage is unavailable; retry the same request when ready."}), 503
    return jsonify({"kind": "skill_command", **result})
