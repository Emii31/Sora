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
_PROPOSALS_WITH_APPROVAL = """SELECT proposals.*, approvals.approved_at FROM proposals
    LEFT JOIN approvals USING (skill_id, version, digest)"""


class ApprovalConflict(ValueError):
    """The request conflicts with the current proposal or skill state."""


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
    if not isinstance(body["capability"], str) or body["capability"] not in {"text.checklist", "notes.checklist"}:
        raise ValueError("Unsupported skill capability.")
    settings = body["settings"]
    allowed = {"heading", "title"} if body["capability"] == "notes.checklist" else {"heading"}
    if not isinstance(settings, dict) or settings.keys() - allowed:
        raise ValueError("Use only the settings supported by this checklist capability.")
    normalized = {"heading": _text(settings.get("heading", ""), "Heading", 80, allow_empty=True)}
    if body["capability"] == "notes.checklist":
        normalized["title"] = _text(settings.get("title"), "Note title", 120)
    return {
        "schema_version": 1,
        "skill_id": skill_id,
        "name": _text(body["name"], "Name", 80),
        "description": _text(body["description"], "Description", 500),
        "capability": body["capability"],
        "settings": normalized,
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
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("""CREATE TABLE IF NOT EXISTS proposals (
            skill_id TEXT NOT NULL, version INTEGER NOT NULL, digest TEXT NOT NULL,
            payload TEXT NOT NULL, created_at TEXT NOT NULL,
            PRIMARY KEY (skill_id, version), UNIQUE (skill_id, digest)
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS approvals (
            skill_id TEXT NOT NULL, version INTEGER NOT NULL, digest TEXT NOT NULL,
            approved_at TEXT NOT NULL,
            PRIMARY KEY (skill_id, version),
            FOREIGN KEY (skill_id, version) REFERENCES proposals (skill_id, version)
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS skill_control_events (
            revision INTEGER PRIMARY KEY, skill_id TEXT NOT NULL,
            version INTEGER, digest TEXT, changed_at TEXT NOT NULL,
            CHECK ((version IS NULL) = (digest IS NULL)),
            FOREIGN KEY (skill_id, version) REFERENCES approvals (skill_id, version)
        )""")
        conn.execute("""CREATE INDEX IF NOT EXISTS skill_control_by_skill
                        ON skill_control_events (skill_id, revision DESC)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS proposal_sources (
            skill_id TEXT NOT NULL, version INTEGER NOT NULL, digest TEXT NOT NULL,
            repository TEXT NOT NULL, ref TEXT NOT NULL, path TEXT NOT NULL,
            url TEXT NOT NULL, source_sha256 TEXT NOT NULL, source_signed INTEGER NOT NULL,
            PRIMARY KEY (skill_id, version),
            FOREIGN KEY (skill_id, version) REFERENCES proposals (skill_id, version)
        )""")
        yield conn


def _proposal(row):
    result = {
        **json.loads(row["payload"]),
        "version": row["version"],
        "digest": row["digest"],
        "created_at": row["created_at"],
        "status": "pending",
    }
    if row["approved_at"] is not None:
        result.update(status="approved", approved_at=row["approved_at"])
    return result


def _attach_source(conn, proposal):
    row = conn.execute(
        "SELECT repository, ref, path, url, source_sha256, source_signed FROM proposal_sources WHERE skill_id=? AND version=?",
        (proposal["skill_id"], proposal["version"]),
    ).fetchone()
    if row:
        proposal["source"] = {"repository": row["repository"], "ref": row["ref"], "path": row["path"], "url": row["url"]}
        proposal["source_sha256"] = row["source_sha256"]
        proposal["source_signed"] = bool(row["source_signed"])
    return proposal


def record_source(account_dir, proposal, source):
    """Persist verified provenance for a pending proposal only."""
    required = {"repository", "ref", "path", "url", "source_sha256", "source_signed"}
    if not isinstance(source, dict) or set(source) != required or source["source_sha256"] != proposal["digest"]:
        raise ValueError("Verified source metadata does not match the proposal digest.")
    with _database(account_dir) as conn:
        conn.execute(
            "INSERT OR REPLACE INTO proposal_sources VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (proposal["skill_id"], proposal["version"], proposal["digest"], source["repository"], source["ref"], source["path"], source["url"], source["source_sha256"], int(bool(source["source_signed"]))),
        )


def submit_proposal(account_dir, body):
    proposal = validate_proposal(body)
    serialized = json.dumps(proposal, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    digest = sha256(serialized.encode("utf-8")).hexdigest()
    skill_id = proposal["skill_id"]
    with _database(account_dir) as conn:
        conn.execute("BEGIN IMMEDIATE")
        previous = conn.execute(
            _PROPOSALS_WITH_APPROVAL + " WHERE proposals.skill_id = ? AND proposals.digest = ?",
            (skill_id, digest),
        ).fetchone()
        if previous:
            return _proposal(previous), False
        latest = conn.execute("SELECT MAX(version) FROM proposals WHERE skill_id = ?", (skill_id,)).fetchone()[0]
        version = (latest or 0) + 1
        created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        conn.execute("INSERT INTO proposals VALUES (?, ?, ?, ?, ?)", (skill_id, version, digest, serialized, created_at))
    return {**proposal, "version": version, "digest": digest, "created_at": created_at, "status": "pending"}, True


def list_proposals(account_dir, offset):
    with _database(account_dir) as conn:
        rows = conn.execute(_PROPOSALS_WITH_APPROVAL + " ORDER BY proposals.rowid DESC LIMIT ? OFFSET ?",
                            (PAGE_SIZE + 1, offset)).fetchall()
        return {
            "proposals": [_attach_source(conn, _proposal(row)) for row in rows[:PAGE_SIZE]],
            "next_offset": offset + PAGE_SIZE if len(rows) > PAGE_SIZE else None,
        }


def review_page(account_dir, offset):
    """Return a phone-ready review bundle without changing any state."""
    page = list_proposals(account_dir, offset)
    for proposal in page["proposals"]:
        control = read_skill_control(account_dir, proposal["skill_id"])
        actions = ["inspect"]
        if proposal["status"] == "pending":
            actions.append("approve")
        if proposal["status"] == "approved":
            actions.extend(["disable", "run"])
        proposal["review"] = {
            "actions": actions,
            "control": control,
            "requires_digest": True,
            "execution_performed": False,
        }
    return page


def read_proposal(account_dir, skill_id, version):
    with _database(account_dir) as conn:
        row = _find_version(conn, skill_id, version)
        return _attach_source(conn, _proposal(row)) if row else None


def _find_version(conn, skill_id, version):
    return conn.execute(
        _PROPOSALS_WITH_APPROVAL + " WHERE proposals.skill_id = ? AND proposals.version = ?",
        (skill_id, version),
    ).fetchone()


def _checked_version(conn, skill_id, version, digest):
    if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError("Supply the proposal's SHA-256 digest.")
    row = _find_version(conn, skill_id, version)
    if row is not None and (row["digest"] != digest or not _payload_matches_digest(row)):
        raise ApprovalConflict("The digest does not match this proposal version. Reload the proposal.")
    return row


def _payload_matches_digest(row):
    return sha256(row["payload"].encode("utf-8")).hexdigest() == row["digest"]


def read_proposal_for_preview(account_dir, skill_id, version):
    with _database(account_dir) as conn:
        row = _find_version(conn, skill_id, version)
    if row is None:
        return None
    if not _payload_matches_digest(row):
        raise ApprovalConflict("The saved proposal does not match its digest.")
    return _proposal(row)


def approve_proposal(account_dir, skill_id, version, digest):
    with _database(account_dir) as conn:
        conn.execute("BEGIN IMMEDIATE")
        row = _checked_version(conn, skill_id, version, digest)
        if row is None:
            return None
        if row["approved_at"] is None:
            approved_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
            conn.execute("INSERT INTO approvals (skill_id, version, digest, approved_at) VALUES (?, ?, ?, ?)",
                         (skill_id, version, digest, approved_at))
            row = _find_version(conn, skill_id, version)
        return _proposal(row)


def _checked_approval(conn, skill_id, version, digest):
    row = _checked_version(conn, skill_id, version, digest)
    if row is not None and row["approved_at"] is None:
        raise ApprovalConflict("Approve this proposal version before using it.")
    return row


def _read_control(conn, skill_id):
    row = conn.execute(
        """SELECT revision, version, digest, changed_at FROM skill_control_events
           WHERE skill_id = ? ORDER BY revision DESC LIMIT 1""",
        (skill_id,),
    ).fetchone()
    if row is None:
        return {"skill_id": skill_id, "mode": "approved_versions", "revision": 0}
    result = {"skill_id": skill_id, "revision": row["revision"], "changed_at": row["changed_at"]}
    if row["version"] is None:
        return {**result, "mode": "disabled"}
    return {**result, "mode": "selected", "version": row["version"], "digest": row["digest"]}


def _skill_exists(conn, skill_id):
    return conn.execute("SELECT 1 FROM proposals WHERE skill_id = ? LIMIT 1", (skill_id,)).fetchone() is not None


def read_skill_control(account_dir, skill_id):
    with _database(account_dir) as conn:
        return _read_control(conn, skill_id) if _skill_exists(conn, skill_id) else None


def set_skill_control(account_dir, skill_id, expected_revision, selection):
    """Append a disablement (None) or selection of an exact approved version."""
    with _database(account_dir) as conn:
        conn.execute("BEGIN IMMEDIATE")
        if not _skill_exists(conn, skill_id):
            return None
        current = _read_control(conn, skill_id)
        if selection is not None:
            version, digest = selection
            if _checked_approval(conn, skill_id, version, digest) is None:
                return None
            unchanged = current.get("version") == version and current.get("digest") == digest
        else:
            version, digest = None, None
            unchanged = current["mode"] == "disabled"
        if unchanged:
            return current
        if current["revision"] != expected_revision:
            raise ApprovalConflict("The skill setting changed. Reload its control state before trying again.")
        changed_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        conn.execute(
            "INSERT INTO skill_control_events (skill_id, version, digest, changed_at) VALUES (?, ?, ?, ?)",
            (skill_id, version, digest, changed_at),
        )
        return _read_control(conn, skill_id)


def read_approved_proposal(account_dir, skill_id, version, digest):
    with _database(account_dir) as conn:
        conn.execute("BEGIN")
        row = _checked_approval(conn, skill_id, version, digest)
        if row is None:
            return None
        control = _read_control(conn, skill_id)
        if control["mode"] == "disabled":
            raise ApprovalConflict("This skill is disabled.")
        if control["mode"] == "selected" and (control["version"], control["digest"]) != (version, digest):
            raise ApprovalConflict("This version is not selected for the skill.")
        return _proposal(row)
