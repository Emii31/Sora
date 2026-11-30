"""Single-use grants and independently revocable credentials for local phones."""

from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import time
from urllib.parse import urlsplit

PHONE_TOKEN_PREFIX = "sora-phone-"
REPLICA_DATASETS = ("core", "notes", "archive", "journals")
CODE_LIFETIME_SECONDS = 300
_CODE = re.compile(r"[A-Za-z0-9_-]{32}")
_TOKEN = re.compile(PHONE_TOKEN_PREFIX + r"[A-Za-z0-9_-]{43}")


def enabled():
    return os.environ.get("SORA_LOCAL_PAIRING") == "1"


def direct_loopback(req):
    if req.remote_addr not in {"127.0.0.1", "::1"}:
        return False
    try:
        return urlsplit(req.host_url).hostname in {"127.0.0.1", "::1", "localhost"}
    except ValueError:
        return False


def protected_connection(req):
    return req.is_secure or direct_loopback(req)


def _digest(secret):
    return sha256(secret.encode("ascii")).hexdigest()


@contextmanager
def _store(admin_dir):
    directory = Path(admin_dir)
    directory.mkdir(mode=0o700, parents=True, exist_ok=True)
    database = directory / "local_pairing.sqlite3"
    try:
        fd = os.open(database, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        pass
    else:
        os.close(fd)
    conn = sqlite3.connect(database)
    try:
        with conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS codes (
                digest TEXT PRIMARY KEY, user_id TEXT NOT NULL, expires_at INTEGER NOT NULL
            )""")
            conn.execute("""CREATE TABLE IF NOT EXISTS phones (
                id TEXT PRIMARY KEY, user_id TEXT NOT NULL, digest TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL, created_at INTEGER NOT NULL
            )""")
            conn.execute("""CREATE TABLE IF NOT EXISTS replica_grants (
                device_id TEXT PRIMARY KEY, user_id TEXT NOT NULL,
                peer_id TEXT NOT NULL, owner_id TEXT NOT NULL, datasets TEXT NOT NULL
            )""")
            conn.execute("""CREATE TABLE IF NOT EXISTS replica_codes (
                digest TEXT PRIMARY KEY, peer_id TEXT NOT NULL,
                owner_id TEXT NOT NULL, datasets TEXT NOT NULL
            )""")
            conn.execute("CREATE TABLE IF NOT EXISTS replica_only_phones (id TEXT PRIMARY KEY)")
            yield conn
    finally:
        conn.close()


def issue_code(admin_dir, user_id):
    code = secrets.token_urlsafe(24)
    now = int(time.time())
    expires = now + CODE_LIFETIME_SECONDS
    with _store(admin_dir) as conn:
        _issue_rows(conn, user_id, code, now, expires)
    return code, expires


def _issue_rows(conn, user_id, code, now, expires):
    conn.execute("DELETE FROM codes WHERE user_id = ? OR expires_at <= ?", (user_id, now))
    conn.execute("DELETE FROM replica_codes WHERE digest NOT IN (SELECT digest FROM codes)")
    conn.execute("INSERT INTO codes VALUES (?, ?, ?)", (_digest(code), user_id, expires))


def issue_replica_code(admin_dir, user_id, peer_id, owner_id, datasets):
    code = secrets.token_urlsafe(24)
    now = int(time.time())
    expires = now + CODE_LIFETIME_SECONDS
    with _store(admin_dir) as conn:
        conn.execute("BEGIN IMMEDIATE")
        _issue_rows(conn, user_id, code, now, expires)
        conn.execute("INSERT INTO replica_codes VALUES (?, ?, ?, ?)",
                     (_digest(code), peer_id, owner_id, json.dumps(datasets)))
    return {"version": 1, "code": code, "expires_at": expires,
            "replica_id": peer_id, "owner_replica_id": owner_id, "datasets": datasets}


def redeem_code(admin_dir, code, name, active_account):
    if not isinstance(code, str) or not _CODE.fullmatch(code):
        return None
    with _store(admin_dir) as conn:
        conn.execute("BEGIN IMMEDIATE")
        now = int(time.time())
        if conn.execute("SELECT 1 FROM replica_codes WHERE digest=?", (_digest(code),)).fetchone():
            return None
        grant = conn.execute("SELECT user_id FROM codes WHERE digest = ? AND expires_at > ?",
                             (_digest(code), now)).fetchone()
        if not grant or not active_account(grant[0]):
            return None
        user_id = grant[0]
        token = PHONE_TOKEN_PREFIX + secrets.token_urlsafe(32)
        device_id = secrets.token_hex(16)
        conn.execute("INSERT INTO phones VALUES (?, ?, ?, ?, ?)",
                     (device_id, user_id, _digest(token), name, now))
        conn.execute("DELETE FROM codes WHERE digest = ?", (_digest(code),))
    return {"user_id": user_id, "device_id": device_id, "token": token}


def redeem_replica_code(admin_dir, code, name, peer_id, active_binding):
    if not isinstance(code, str) or not _CODE.fullmatch(code):
        return None
    with _store(admin_dir) as conn:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("""SELECT c.user_id, r.peer_id, r.owner_id, r.datasets FROM codes c
            JOIN replica_codes r ON r.digest=c.digest WHERE c.digest=? AND c.expires_at>?""",
            (_digest(code), int(time.time()))).fetchone()
        if not row or row[1] != peer_id or not active_binding(row[0], row[2], peer_id):
            return None
        user_id, _, owner_id, scopes = row
        device_id = secrets.token_hex(16)
        token = PHONE_TOKEN_PREFIX + secrets.token_urlsafe(32)
        conn.execute("INSERT INTO phones VALUES (?, ?, ?, ?, ?)",
                     (device_id, user_id, _digest(token), name, int(time.time())))
        conn.execute("INSERT INTO replica_grants VALUES (?, ?, ?, ?, ?)",
                     (device_id, user_id, peer_id, owner_id, scopes))
        conn.execute("INSERT INTO replica_only_phones VALUES (?)", (device_id,))
        conn.execute("DELETE FROM codes WHERE digest=?", (_digest(code),))
        conn.execute("DELETE FROM replica_codes WHERE digest=?", (_digest(code),))
    return {"user_id": user_id, "device_id": device_id, "token": token,
            "replica_id": peer_id, "owner_replica_id": owner_id, "datasets": json.loads(scopes)}


def phone_for_token(admin_dir, token):
    if not _TOKEN.fullmatch(token):
        return None
    with _store(admin_dir) as conn:
        return conn.execute("SELECT user_id, id FROM phones WHERE digest = ?", (_digest(token),)).fetchone()


def user_for_token(admin_dir, token):
    phone = phone_for_token(admin_dir, token)
    return phone[0] if phone else None


def list_phones(admin_dir, user_id):
    with _store(admin_dir) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute(
            "SELECT id, name, created_at FROM phones WHERE user_id = ? ORDER BY created_at, id", (user_id,))]


def revoke_phone(admin_dir, user_id, device_id):
    with _store(admin_dir) as conn:
        conn.execute("""DELETE FROM replica_only_phones WHERE id=? AND EXISTS
            (SELECT 1 FROM phones WHERE id=? AND user_id=?)""", (device_id, device_id, user_id))
        conn.execute("DELETE FROM replica_grants WHERE user_id=? AND device_id=?", (user_id, device_id))
        return conn.execute("DELETE FROM phones WHERE user_id = ? AND id = ?", (user_id, device_id)).rowcount == 1


def replica_only_phone(admin_dir, device_id):
    with _store(admin_dir) as conn:
        return conn.execute("SELECT 1 FROM replica_only_phones WHERE id=?", (device_id,)).fetchone() is not None


def bind_replica(admin_dir, user_id, device_id, peer_id, owner_id, datasets):
    """Owner-selected immutable identities; scope changes are explicit and repeatable."""
    with _store(admin_dir) as conn:
        conn.execute("BEGIN IMMEDIATE")
        if not conn.execute("SELECT 1 FROM phones WHERE id=? AND user_id=?", (device_id, user_id)).fetchone():
            return None
        previous = conn.execute("SELECT peer_id, owner_id FROM replica_grants WHERE device_id=?", (device_id,)).fetchone()
        if previous and previous != (peer_id, owner_id):
            raise ValueError("Remove the old replica binding before changing identities")
        conn.execute("INSERT OR REPLACE INTO replica_grants VALUES (?, ?, ?, ?, ?)",
                     (device_id, user_id, peer_id, owner_id, json.dumps(datasets)))
    return {"device_id": device_id, "replica_id": peer_id, "owner_replica_id": owner_id, "datasets": datasets}


def replica_grant(admin_dir, user_id, device_id):
    with _store(admin_dir) as conn:
        row = conn.execute("""SELECT g.peer_id, g.owner_id, g.datasets FROM replica_grants g
            JOIN phones p ON p.id=g.device_id AND p.user_id=g.user_id
            WHERE g.device_id=? AND g.user_id=?""", (device_id, user_id)).fetchone()
        return {"replica_id": row[0], "owner_replica_id": row[1], "datasets": json.loads(row[2])} if row else None


def unbind_replica(admin_dir, user_id, device_id):
    with _store(admin_dir) as conn:
        return conn.execute("DELETE FROM replica_grants WHERE user_id=? AND device_id=?",
                            (user_id, device_id)).rowcount == 1
