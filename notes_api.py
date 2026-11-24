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
        conn.execute("""CREATE TABLE IF NOT EXISTS notes (
            id TEXT PRIMARY KEY NOT NULL, title TEXT NOT NULL,
            content TEXT NOT NULL, created_at TEXT NOT NULL
        )""")
        yield conn


@notes_bp.post("")
def create_note():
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
    title = body.get("title")
    content = body.get("content")
    title = title.strip() if isinstance(title, str) else ""
    if not 1 <= len(title) <= 120 or not title.isprintable():
        abort(400, description="Enter a title with 1 to 120 printable characters")
    if not isinstance(content, str) or len(content) > 10000 or not content.strip():
        abort(400, description="Enter note content with 1 to 10,000 characters")
    try:
        content.encode("utf-8")
    except UnicodeEncodeError:
        abort(400, description="Enter valid Unicode note content")
    note = {
        "id": str(uuid4()),
        "title": title,
        "content": content,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    with _notes_db() as conn:
        conn.execute("INSERT INTO notes (id, title, content, created_at) VALUES (:id, :title, :content, :created_at)", note)
    return jsonify(note), 201


@notes_bp.get("")
def list_notes():
    offset = request.args.get("offset", "0")
    if not offset.isascii() or not offset.isdecimal() or len(offset) > 9:
        abort(400, description="Use a nonnegative numeric offset")
    offset = int(offset)
    with _notes_db() as conn:
        rows = conn.execute(
            "SELECT id, title, created_at FROM notes ORDER BY rowid DESC LIMIT ? OFFSET ?",
            (PAGE_SIZE + 1, offset),
        ).fetchall()
    next_offset = offset + PAGE_SIZE if len(rows) > PAGE_SIZE else None
    return jsonify({"notes": [dict(row) for row in rows[:PAGE_SIZE]], "next_offset": next_offset})


@notes_bp.get("/<uuid:note_id>")
def read_note(note_id):
    with _notes_db() as conn:
        row = conn.execute("SELECT id, title, content, created_at FROM notes WHERE id = ?", (str(note_id),)).fetchone()
    if row is None:
        abort(404)
    return jsonify(dict(row))
