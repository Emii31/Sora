"""An approved declarative skill can save one checklist note per request UUID."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
from uuid import UUID, uuid4

from checklist_skill import format_checklist
import notes_api
import skill_proposals
import storage


def request_uuid(value):
    try:
        if not isinstance(value, str) or str(UUID(value)) != value:
            raise ValueError()
    except ValueError:
        raise ValueError("Supply a canonical request_id UUID; reuse it only for an identical retry.") from None
    return value


def save_checklist(account_dir, skill_id, version, digest, text, request_id):
    request_id = request_uuid(request_id)
    directory = Path(account_dir)
    if directory.resolve() != Path(storage.get_data_dir()).resolve():
        raise ValueError("Use the authenticated account's notes store.")
    # Check before initializing the notes schema; recheck under the write lock.
    initial = skill_proposals.read_approved_proposal(directory, skill_id, version, digest)
    if initial is None or initial["capability"] != "notes.checklist":
        raise skill_proposals.ApprovalConflict("The approved note capability is unavailable.")
    markdown = format_checklist(text, initial["settings"]["heading"])
    fingerprint = sha256(json.dumps([skill_id, version, digest, text], ensure_ascii=False,
                                    separators=(",", ":")).encode("utf-8")).hexdigest()
    notes_path = directory / "personal_notes.sqlite3"
    if notes_path.is_symlink() or (directory / "skill_proposals.sqlite3").is_symlink():
        raise ValueError("Use account-local regular database files.")
    with notes_api._notes_db():
        pass
    with skill_proposals._database(directory) as conn:
        conn.execute("ATTACH DATABASE ? AS skill_notes", (str(notes_path),))
        # Atomic multi-file commit requires rollback journals, not WAL.
        for database in ("main", "skill_notes"):
            if conn.execute(f"PRAGMA {database}.journal_mode").fetchone()[0] != "delete":
                raise skill_proposals.ApprovalConflict("Note skills require the existing rollback-journal stores.")
            conn.execute(f"PRAGMA {database}.synchronous = FULL")
        conn.execute("BEGIN IMMEDIATE")
        row = skill_proposals._checked_approval(conn, skill_id, version, digest)
        control = skill_proposals._read_control(conn, skill_id)
        if row is None or control["mode"] == "disabled":
            raise skill_proposals.ApprovalConflict("This skill is unavailable or disabled.")
        if control["mode"] == "selected" and (control["version"], control["digest"]) != (version, digest):
            raise skill_proposals.ApprovalConflict("This version is not selected for the skill.")
        conn.execute("""CREATE TABLE IF NOT EXISTS note_skill_runs (
            request_id TEXT PRIMARY KEY, skill_id TEXT NOT NULL, version INTEGER NOT NULL,
            digest TEXT NOT NULL, request_hash TEXT NOT NULL, note_id TEXT NOT NULL,
            created_at TEXT NOT NULL, FOREIGN KEY(skill_id,version) REFERENCES proposals(skill_id,version)
        )""")
        previous = conn.execute("SELECT * FROM note_skill_runs WHERE request_id=?", (request_id,)).fetchone()
        if previous and previous["request_hash"] != fingerprint:
            raise skill_proposals.ApprovalConflict("This request_id already belongs to a different invocation.")
        if previous:
            note_id = previous["note_id"]
        else:
            note_id, created = str(uuid4()), datetime.now(timezone.utc).isoformat(timespec="seconds")
            conn.execute("INSERT INTO skill_notes.notes (id,title,content,created_at) VALUES (?,?,?,?)",
                         (note_id, initial["settings"]["title"], markdown, created))
            conn.execute("INSERT INTO note_skill_runs VALUES (?,?,?,?,?,?,?)",
                         (request_id, skill_id, version, digest, fingerprint, note_id, created))
        note = conn.execute("SELECT id,title,content,created_at,revision FROM skill_notes.notes WHERE id=?", (note_id,)).fetchone()
        return {"skill_id": skill_id, "version": version, "digest": digest, "markdown": markdown,
                "request_id": request_id, "note_id": note_id, "note": dict(note) if note else None,
                "replayed": previous is not None,
                "outcome": "created" if previous is None else ("existing_note" if note else "note_deleted")}
