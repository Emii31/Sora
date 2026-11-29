"""Offline core-memory replicas with causal versions and explicit conflicts.

Account identity and transport authentication belong to the caller. No supplied
document key becomes a path. Each account database has one active backend owner.
"""
from contextlib import closing, contextmanager
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import threading
from uuid import UUID, uuid4

LABELS = ("human", "persona")
MAX_CLOCK = 64
MAX_COUNTER = 2**53 - 1
_locks = {}
_locks_guard = threading.Lock()


class SyncError(ValueError):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def replica_id(value):
    try:
        if not isinstance(value, str) or str(UUID(value)) != value:
            raise ValueError()
    except (ValueError, AttributeError):
        raise SyncError("Use the replica ID returned by the other device") from None
    return value


def dominates(left, right):
    return all(left.get(key, 0) >= count for key, count in right.items())


def joined(left, right):
    result = {key: max(left.get(key, 0), right.get(key, 0)) for key in left.keys() | right.keys()}
    if len(result) > MAX_CLOCK:
        raise SyncError("Replica history exceeds the supported device limit", 409)
    return result


def validate_record(record):
    if not isinstance(record, dict) or set(record) != {"key", "content", "clock", "sha256"}:
        raise SyncError("Invalid memory record")
    if record["key"] not in LABELS:
        raise SyncError("Only human and persona core blocks can be synchronized")
    content = record["content"]
    if content is not None and (not isinstance(content, str) or not 1 <= len(content) <= 5000):
        raise SyncError("Memory content must be null or 1 to 5000 characters")
    try:
        canonical(record).encode("utf-8")
    except UnicodeError:
        raise SyncError("Memory records must contain valid Unicode") from None
    clock = record["clock"]
    if not isinstance(clock, dict) or len(clock) > MAX_CLOCK:
        raise SyncError("Invalid memory version")
    for key, count in clock.items():
        replica_id(key)
        if type(count) is not int or not 1 <= count <= MAX_COUNTER:
            raise SyncError("Invalid memory version counter")
    if not clock and content is not None:
        raise SyncError("Nonempty memories need a causal version")
    if record["sha256"] != digest(content):
        raise SyncError("Memory content checksum mismatch")
    return record


class CoreBlocks:
    """Use the existing account-scoped storage and compare-and-set contract."""
    def read(self):
        import core_memory
        return core_memory.get_snapshot()

    def write(self, key, content, revision):
        import core_memory
        return core_memory.set_block(key, content or "", revision)


class MemoryReplica:
    def __init__(self, path, blocks=None):
        self.path = str(Path(path).absolute())
        self.blocks = blocks or CoreBlocks()
        with _locks_guard:
            self.lock = _locks.setdefault(self.path, threading.RLock())
        with self._session() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS peers (id TEXT PRIMARY KEY);
                CREATE TABLE IF NOT EXISTS records (
                    key TEXT PRIMARY KEY, content TEXT, clock TEXT NOT NULL, seen_revision INTEGER NOT NULL);
                CREATE TABLE IF NOT EXISTS conflicts (
                    id TEXT PRIMARY KEY, key TEXT NOT NULL, incoming TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS applications (
                    key TEXT PRIMARY KEY, incoming TEXT NOT NULL, before_clock TEXT NOT NULL,
                    expected_revision INTEGER NOT NULL);
            """)
            db.execute("INSERT OR IGNORE INTO metadata VALUES ('replica_id', ?)", (str(uuid4()),))
            self.id = db.execute("SELECT value FROM metadata WHERE key='replica_id'").fetchone()[0]

    @contextmanager
    def _session(self):
        with self.lock:
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
            fd = os.open(self.path, os.O_CREAT | os.O_WRONLY, 0o600)
            os.close(fd)
            os.chmod(self.path, 0o600)
            with closing(sqlite3.connect(self.path, timeout=10)) as db, db:
                db.row_factory = sqlite3.Row
                yield db

    def identity(self):
        with self._session() as db:
            return {"replica_id": self.id, "protocol": 1, "scope": "core-memory",
                    "peers": [row[0] for row in db.execute("SELECT id FROM peers ORDER BY id")]}

    def trust(self, peer):
        peer = replica_id(peer)
        if peer == self.id:
            raise SyncError("A replica cannot be its own peer")
        with self._session() as db:
            if (not db.execute("SELECT 1 FROM peers WHERE id=?", (peer,)).fetchone()
                    and db.execute("SELECT count(*) FROM peers").fetchone()[0] >= 32):
                raise SyncError("The peer limit has been reached", 409)
            db.execute("INSERT OR IGNORE INTO peers VALUES (?)", (peer,))

    def untrust(self, peer):
        with self._session() as db:
            db.execute("DELETE FROM peers WHERE id=?", (replica_id(peer),))

    def _record(self, db, key):
        row = db.execute("SELECT * FROM records WHERE key=?", (key,)).fetchone()
        if row is None:
            return {"key": key, "content": None, "clock": {}, "sha256": digest(None)}, -1
        return {"key": key, "content": row["content"], "clock": json.loads(row["clock"]),
                "sha256": digest(row["content"])}, row["seen_revision"]

    def _put(self, db, record, revision):
        db.execute("INSERT OR REPLACE INTO records VALUES (?, ?, ?, ?)",
                   (record["key"], record["content"], canonical(record["clock"]), revision))

    def _tick(self, clock):
        clock = dict(clock)
        clock[self.id] = clock.get(self.id, 0) + 1
        if len(clock) > MAX_CLOCK or clock[self.id] > MAX_COUNTER:
            raise SyncError("Replica version limit reached", 409)
        return clock

    def _conflict(self, db, incoming):
        identifier = digest(incoming)
        if (not db.execute("SELECT 1 FROM conflicts WHERE id=?", (identifier,)).fetchone()
                and db.execute("SELECT count(*) FROM conflicts").fetchone()[0] >= 128):
            raise SyncError("Review existing memory conflicts before importing more", 409)
        db.execute("INSERT OR IGNORE INTO conflicts VALUES (?, ?, ?)",
                   (identifier, incoming["key"], canonical(incoming)))
        return identifier

    def _prune_conflicts(self, db):
        for row in db.execute("SELECT * FROM conflicts").fetchall():
            local, _ = self._record(db, row["key"])
            if dominates(local["clock"], json.loads(row["incoming"])["clock"]):
                db.execute("DELETE FROM conflicts WHERE id=?", (row["id"],))

    def _recover(self, db):
        """Finish durable apply intents, preserving edits made during an import."""
        for row in db.execute("SELECT * FROM applications ORDER BY key").fetchall():
            incoming = json.loads(row["incoming"])
            key = row["key"]
            actual = self.blocks.read()[key]
            expected = row["expected_revision"]
            already_applied = (actual["content"] or None) == incoming["content"] and actual["revision"] == expected + 1
            if actual["revision"] == expected:
                result = self.blocks.write(key, incoming["content"], expected)
                if result.get("ok"):
                    actual = {"content": incoming["content"] or "", "revision": result["revision"]}
                    already_applied = True
                else:
                    actual = self.blocks.read()[key]
            if already_applied:
                self._put(db, incoming, actual["revision"])
            else:
                # A real local writer won the race. Keep both versions.
                local = {"key": key, "content": actual["content"] or None,
                         "clock": self._tick(json.loads(row["before_clock"])),
                         "sha256": digest(actual["content"] or None)}
                self._put(db, local, actual["revision"])
                self._conflict(db, incoming)
            db.execute("DELETE FROM applications WHERE key=?", (key,))
            db.commit()

    def _scan(self, db):
        self._recover(db)
        blocks = self.blocks.read()
        for key in LABELS:
            actual = blocks[key]
            content = actual["content"] or None
            record, seen = self._record(db, key)
            if content != record["content"] or (seen != actual["revision"] and (seen >= 0 or actual["revision"] > 0)):
                record.update(content=content, clock=self._tick(record["clock"]), sha256=digest(content))
            self._put(db, record, actual["revision"])

    def export(self):
        with self._session() as db:
            self._scan(db)
            records = [validate_record(self._record(db, key)[0]) for key in LABELS]
            return {"protocol": 1, "scope": "core-memory", "replica_id": self.id, "records": records}

    def _apply(self, db, incoming, current):
        _, seen_revision = self._record(db, incoming["key"])
        # Record the compare-and-set intent before touching the JSON projection.
        db.execute("INSERT INTO applications VALUES (?, ?, ?, ?)",
                   (incoming["key"], canonical(incoming), canonical(current["clock"]), seen_revision))
        db.commit()
        self._recover(db)

    def receive(self, bundle):
        if (not isinstance(bundle, dict) or set(bundle) != {"protocol", "scope", "replica_id", "records"}
                or type(bundle.get("protocol")) is not int or bundle["protocol"] != 1
                or bundle.get("scope") != "core-memory"):
            raise SyncError("Unsupported memory sync bundle")
        source = replica_id(bundle["replica_id"])
        incoming = bundle["records"]
        if not isinstance(incoming, list) or not 1 <= len(incoming) <= len(LABELS):
            raise SyncError("A bundle needs one or two core-memory records")
        records = [validate_record(item) for item in incoming]
        if len({item["key"] for item in records}) != len(records):
            raise SyncError("Duplicate memory records")
        with self._session() as db:
            if not db.execute("SELECT 1 FROM peers WHERE id=?", (source,)).fetchone():
                raise SyncError("Approve this peer from the local owner account first", 403)
            self._scan(db)
            self._prune_conflicts(db)
            # Reject protocol corruption across the entire packet before applying any record.
            for remote in records:
                local, _ = self._record(db, remote["key"])
                joined(local["clock"], remote["clock"])
                if remote["clock"].get(self.id, 0) > local["clock"].get(self.id, 0):
                    raise SyncError("Peer claims an unknown local version", 409)
                if remote["clock"] == local["clock"] and remote["content"] != local["content"]:
                    raise SyncError("Equal versions have different memory content", 409)
            for remote in records:
                local, seen = self._record(db, remote["key"])
                if remote["content"] == local["content"]:
                    local["clock"] = joined(local["clock"], remote["clock"])
                    self._put(db, local, seen)
                elif dominates(local["clock"], remote["clock"]):
                    continue
                elif dominates(remote["clock"], local["clock"]):
                    self._apply(db, remote, local)
                else:
                    self._conflict(db, remote)
            self._prune_conflicts(db)
            return {"ok": True, "conflicts": db.execute("SELECT count(*) FROM conflicts").fetchone()[0]}

    def conflicts(self):
        with self._session() as db:
            self._scan(db)
            self._prune_conflicts(db)
            result = []
            for row in db.execute("SELECT * FROM conflicts ORDER BY id"):
                local, _ = self._record(db, row["key"])
                remote = json.loads(row["incoming"])
                if dominates(local["clock"], remote["clock"]):
                    continue
                result.append({"id": row["id"], "local": local, "incoming": remote,
                               "expected_version": digest(local)})
            return result

    def resolve(self, identifier, expected, choice):
        if not isinstance(choice, str) or choice not in {"local", "incoming"}:
            raise SyncError("Choose local or incoming after reviewing the conflict")
        with self._session() as db:
            self._scan(db)
            row = db.execute("SELECT * FROM conflicts WHERE id=?", (identifier,)).fetchone()
            if row is None:
                raise SyncError("Conflict not found", 404)
            incoming = json.loads(row["incoming"])
            local, _ = self._record(db, incoming["key"])
            if expected != digest(local):
                raise SyncError("Local memory changed; review the conflict again", 409)
            if dominates(local["clock"], incoming["clock"]):
                raise SyncError("This conflict has already been superseded", 409)
            chosen = dict(local if choice == "local" else incoming)
            chosen["clock"] = self._tick(joined(local["clock"], incoming["clock"]))
            self._apply(db, chosen, local)
            final, _ = self._record(db, chosen["key"])
            if final["clock"] != chosen["clock"]:
                raise SyncError("Memory changed while resolving; review it again", 409)
            db.execute("DELETE FROM conflicts WHERE id=?", (identifier,))
            return {"ok": True}
