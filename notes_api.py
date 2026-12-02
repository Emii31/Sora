"""Account-scoped personal notes stored on the laptop."""

from contextlib import closing, contextmanager
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sqlite3
from uuid import uuid4

from flask import Blueprint, abort, g, jsonify, request

import storage

notes_bp = Blueprint("notes", __name__, url_prefix="/api/notes")
PAGE_SIZE = 50
MAX_BODY_BYTES = 128 * 1024


@notes_bp.before_request
def require_account_bearer():
    if request.method != "OPTIONS" and (
        not request.headers.get("Authorization", "").startswith("Bearer ") or not g.user_data_dir
    ):
        abort(401)


@notes_bp.after_request
def prevent_note_caching(response):
    response.headers["Cache-Control"] = "no-store"
    return response


@contextmanager
def _notes_db():
    path = Path(storage.get_data_dir()) / "personal_notes.sqlite3"
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        pass
    else:
        os.close(fd)
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.row_factory = sqlite3.Row
        if conn.execute("PRAGMA user_version").fetchone()[0] == 0:
            conn.execute("BEGIN IMMEDIATE")
            if conn.execute("PRAGMA user_version").fetchone()[0] == 0:
                conn.execute("""CREATE TABLE IF NOT EXISTS notes (
                    id TEXT PRIMARY KEY NOT NULL, title TEXT NOT NULL,
                    content TEXT NOT NULL, created_at TEXT NOT NULL
                )""")
                conn.execute("ALTER TABLE notes ADD COLUMN revision INTEGER NOT NULL DEFAULT 1")
                conn.execute("PRAGMA user_version = 1")
        yield conn


def _note_body():
    if not request.is_json:
        abort(415)
    raw = request.stream.read(MAX_BODY_BYTES + 1)
    if len(raw) > MAX_BODY_BYTES:
        abort(413)
    try:
        body = json.loads(raw)
    except (ValueError, RecursionError):
        abort(400, description="Expected a JSON object with a title and content")
    if not isinstance(body, dict):
        abort(400, description="Expected a JSON object with a title and content")
    return body


def _validate_note(title, content):
    title = title.strip() if isinstance(title, str) else ""
    if not 1 <= len(title) <= 120 or not title.isprintable():
        abort(400, description="Enter a title with 1 to 120 printable characters")
    if not isinstance(content, str) or len(content) > 10000 or not content.strip():
        abort(400, description="Enter note content with 1 to 10,000 characters")
    try:
        content.encode("utf-8")
    except UnicodeEncodeError:
        abort(400, description="Enter valid Unicode note content")
    return title, content


@notes_bp.post("")
def create_note():
    body = _note_body()
    return jsonify(create_personal_note(body.get("title"), body.get("content"))), 201


def create_personal_note(title, content):
    title, content = _validate_note(title, content)
    note = {
        "id": str(uuid4()),
        "title": title,
        "content": content,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "revision": 1,
    }
    with _notes_db() as conn:
        conn.execute("INSERT INTO notes (id, title, content, created_at) VALUES (:id, :title, :content, :created_at)", note)
    return note


@notes_bp.get("")
def list_notes():
    return jsonify(get_personal_notes(request.args.get("offset", "0")))


def get_personal_notes(offset):
    if not offset.isascii() or not offset.isdecimal() or len(offset) > 9:
        abort(400, description="Use a nonnegative numeric offset")
    offset = int(offset)
    with _notes_db() as conn:
        rows = conn.execute(
            "SELECT id, title, created_at FROM notes ORDER BY rowid DESC LIMIT ? OFFSET ?",
            (PAGE_SIZE + 1, offset),
        ).fetchall()
    next_offset = offset + PAGE_SIZE if len(rows) > PAGE_SIZE else None
    return {"notes": [dict(row) for row in rows[:PAGE_SIZE]], "next_offset": next_offset}


@notes_bp.get("/<uuid:note_id>")
def read_note(note_id):
    return jsonify(get_personal_note(str(note_id)))


def get_personal_note(note_id):
    with _notes_db() as conn:
        row = _find_note(conn, note_id)
    return dict(row)


def get_personal_note_by_title(title):
    """Resolve an exact title (ASCII case insensitive); never choose duplicates."""
    if not isinstance(title, str) or not 1 <= len(title) <= 120 or not title.isprintable():
        abort(400, description="Use the exact note title.")
    with _notes_db() as conn:
        rows = conn.execute("SELECT id FROM notes WHERE title = ? COLLATE NOCASE LIMIT 2", (title,)).fetchall()
        if not rows:
            abort(404)
        if len(rows) != 1:
            abort(409, description="More than one note has this title. Choose a note by its ID from /note list.")
        return dict(_find_note(conn, rows[0]["id"]))


def _find_note(conn, note_id):
    row = conn.execute(
        "SELECT id, title, content, created_at, revision FROM notes WHERE id = ?", (note_id,),
    ).fetchone()
    if row is None:
        abort(404)
    return row


def _require_revision(revision):
    if type(revision) is not int or not 1 <= revision < 2**63:
        abort(400, description="Provide the positive integer revision returned by the note")
    return revision


def _require_mutation(cursor, note_id):
    if cursor.rowcount == 0:
        _find_note(cursor.connection, note_id)
        abort(409, description="This note changed. Reload it before trying again.")


@notes_bp.put("/<uuid:note_id>")
def update_note(note_id):
    body = _note_body()
    return jsonify(edit_personal_note(str(note_id), body.get("revision"), body.get("title"), body.get("content")))


def edit_personal_note(note_id, revision, title, content):
    title, content = _validate_note(title, content)
    revision = _require_revision(revision)
    with _notes_db() as conn:
        cursor = conn.execute(
            "UPDATE notes SET title = ?, content = ?, revision = revision + 1 WHERE id = ? AND revision = ?",
            (title, content, note_id, revision),
        )
        _require_mutation(cursor, note_id)
        note = dict(_find_note(conn, note_id))
    return note


@notes_bp.delete("/<uuid:note_id>")
def delete_note(note_id):
    remove_personal_note(str(note_id), parse_revision(request.args.get("revision", "")))
    return "", 204


def parse_revision(value):
    return int(value) if value.isascii() and value.isdecimal() and len(value) <= 19 else None


def remove_personal_note(note_id, revision):
    revision = _require_revision(revision)
    with _notes_db() as conn:
        cursor = conn.execute("DELETE FROM notes WHERE id = ? AND revision = ?", (note_id, revision))
        _require_mutation(cursor, note_id)
