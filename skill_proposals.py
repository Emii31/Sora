"""Store immutable, declarative skill proposals for local review."""

from contextlib import closing, contextmanager
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3

PAGE_SIZE = 50


def _text(value, label, limit, allow_empty=False):
    if not isinstance(value, str):
        raise ValueError(f"{label} must be text.")
    value = value.strip()
    if len(value) > limit or (value and not value.isprintable()) or (not value and not allow_empty):
        raise ValueError(f"{label} must contain at most {limit} printable characters.")
    return value


def validate_proposal(body):
    fields = {"schema_version", "skill_id", "name", "description", "capability", "settings"}
    if not isinstance(body, dict) or body.keys() != fields:
        raise ValueError("Supply the six proposal fields defined by schema version 1.")
    if type(body["schema_version"]) is not int or body["schema_version"] != 1:
        raise ValueError("Unsupported skill proposal schema version.")
    skill_id = body["skill_id"]
    if not isinstance(skill_id, str) or not re.fullmatch(r"[a-z][a-z0-9-]{0,47}", skill_id):
        raise ValueError("Use a skill ID with up to 48 lowercase letters, digits and hyphens.")
    if body["capability"] != "text.checklist":
        raise ValueError("Unsupported skill capability.")
    settings = body["settings"]
    if not isinstance(settings, dict) or settings.keys() - {"heading"}:
        raise ValueError("Checklist settings may include only a heading.")
    return {
        "schema_version": 1,
        "skill_id": skill_id,
        "name": _text(body["name"], "Name", 80),
        "description": _text(body["description"], "Description", 500),
        "capability": "text.checklist",
        "settings": {"heading": _text(settings.get("heading", ""), "Heading", 80, allow_empty=True)},
    }


@contextmanager
def _database(account_dir):
    path = Path(account_dir) / "skill_proposals.sqlite3"
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        pass
    else:
        os.close(fd)
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.row_factory = sqlite3.Row
        conn.execute("""CREATE TABLE IF NOT EXISTS proposals (
            skill_id TEXT NOT NULL, version INTEGER NOT NULL, digest TEXT NOT NULL,
            payload TEXT NOT NULL, created_at TEXT NOT NULL,
            PRIMARY KEY (skill_id, version), UNIQUE (skill_id, digest)
        )""")
        yield conn


def _proposal(row):
    return {
        **json.loads(row["payload"]),
        "version": row["version"],
        "digest": row["digest"],
        "created_at": row["created_at"],
        "status": "pending",
    }


def submit_proposal(account_dir, body):
    proposal = validate_proposal(body)
    serialized = json.dumps(proposal, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    digest = sha256(serialized.encode("utf-8")).hexdigest()
    skill_id = proposal["skill_id"]
    with _database(account_dir) as conn:
        conn.execute("BEGIN IMMEDIATE")
        previous = conn.execute("SELECT * FROM proposals WHERE skill_id = ? AND digest = ?", (skill_id, digest)).fetchone()
        if previous:
            return _proposal(previous), False
        latest = conn.execute("SELECT MAX(version) FROM proposals WHERE skill_id = ?", (skill_id,)).fetchone()[0]
        version = (latest or 0) + 1
        created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        conn.execute("INSERT INTO proposals VALUES (?, ?, ?, ?, ?)", (skill_id, version, digest, serialized, created_at))
    return {**proposal, "version": version, "digest": digest, "created_at": created_at, "status": "pending"}, True


def list_proposals(account_dir, offset):
    with _database(account_dir) as conn:
        rows = conn.execute("SELECT * FROM proposals ORDER BY rowid DESC LIMIT ? OFFSET ?",
                            (PAGE_SIZE + 1, offset)).fetchall()
    return {
        "proposals": [_proposal(row) for row in rows[:PAGE_SIZE]],
        "next_offset": offset + PAGE_SIZE if len(rows) > PAGE_SIZE else None,
    }


def read_proposal(account_dir, skill_id, version):
    with _database(account_dir) as conn:
        row = conn.execute("SELECT * FROM proposals WHERE skill_id = ? AND version = ?", (skill_id, version)).fetchone()
    return _proposal(row) if row else None
