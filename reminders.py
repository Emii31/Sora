"""Account-local one-shot reminders with revision checks and leased delivery."""
from contextlib import closing, contextmanager
from datetime import datetime, timezone
import hashlib
import hmac
import os
from pathlib import Path
import secrets
import sqlite3
from uuid import UUID, uuid4
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


class ReminderError(ValueError):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def utc_now():
    return datetime.now(timezone.utc).replace(microsecond=0)


def stamp(value):
    return value.astimezone(timezone.utc).isoformat(timespec="seconds")


def schedule_time(local_time, zone, fold=None):
    if not isinstance(local_time, str) or len(local_time) != 16:
        raise ReminderError("Use local_time in YYYY-MM-DD HH:MM format")
    try:
        naive = datetime.strptime(local_time, "%Y-%m-%d %H:%M")
        if naive.strftime("%Y-%m-%d %H:%M") != local_time:
            raise ValueError()
        if not isinstance(zone, str) or not zone or len(zone) > 128 or not zone.isascii() or not zone.isprintable():
            raise ValueError()
        tz = ZoneInfo(zone)
    except (ValueError, ZoneInfoNotFoundError):
        raise ReminderError("Use a valid date and an explicit IANA timezone, such as Asia/Dhaka") from None
    if fold is not None and (type(fold) is not int or fold not in (0, 1)):
        raise ReminderError("fold must be 0 or 1 when the clock repeats")
    valid = {}
    for choice in (0, 1):
        aware = naive.replace(tzinfo=tz, fold=choice)
        if aware.astimezone(timezone.utc).astimezone(tz).replace(tzinfo=None) == naive:
            valid[choice] = aware
    if not valid:
        raise ReminderError("That local time does not exist because the clock changes; choose another time")
    if fold is None and len({item.utcoffset() for item in valid.values()}) > 1:
        raise ReminderError("That local time occurs twice; provide fold 0 for the first or 1 for the second")
    choice = 0 if fold is None else fold
    if choice not in valid:
        raise ReminderError("Invalid local time")
    return stamp(valid[choice]), choice


def revision_value(value):
    if type(value) is not int or not 1 <= value < 2**63 - 1:
        raise ReminderError("Provide the current positive integer revision")
    return value


def _hash(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def public(row):
    return {key: row[key] for key in ("id", "title", "due_at", "timezone", "local_time", "fold",
            "commitment_id", "state", "revision", "created_at", "updated_at", "delivery_id", "delivered_at")}


def _notify_native_schedule_changed():
    """Best-effort refresh of an already owner-enabled Android consumer only."""
    if os.environ.get("MIRU_ANDROID") != "1":
        return
    try:
        from java import jclass
        jclass("com.miru.companion.MiruConnectionService").refreshLocalReminders()
    except Exception:
        # Committed reminders remain durable; normal polling/reopen can recover.
        pass


class ReminderStore:
    def __init__(self, directory, *, clock=None, active_commitments=None):
        self.path = Path(directory) / "reminders.sqlite3"
        self.clock = clock or utc_now
        self.active_commitments = active_commitments

    @contextmanager
    def db(self):
        try:
            fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            pass
        else:
            os.close(fd)
        with closing(sqlite3.connect(self.path, timeout=10)) as conn, conn:
            conn.row_factory = sqlite3.Row
            conn.execute("BEGIN IMMEDIATE")
            conn.execute("""CREATE TABLE IF NOT EXISTS reminders (
                id TEXT PRIMARY KEY, title TEXT NOT NULL, due_at TEXT NOT NULL,
                timezone TEXT NOT NULL, local_time TEXT NOT NULL, fold INTEGER NOT NULL,
                commitment_id TEXT, state TEXT NOT NULL, revision INTEGER NOT NULL,
                created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
                delivery_id TEXT NOT NULL, lease_hash TEXT, lease_until TEXT,
                consumer TEXT, delivered_at TEXT
            )""")
            conn.execute("CREATE INDEX IF NOT EXISTS reminder_due ON reminders(state, due_at)")
            yield conn

    def _find(self, conn, identity):
        try:
            if not isinstance(identity, str) or str(UUID(identity)) != identity:
                raise ValueError()
        except ValueError:
            raise ReminderError("Use a valid reminder ID") from None
        row = conn.execute("SELECT * FROM reminders WHERE id = ?", (identity,)).fetchone()
        if row is None:
            raise ReminderError("Reminder not found", 404)
        return row

    def _validate(self, title, local_time, zone, fold, commitment_id):
        if not isinstance(title, str) or not 1 <= len(title.strip()) <= 240 or not title.isprintable():
            raise ReminderError("Enter a reminder title with 1 to 240 printable characters")
        due, fold = schedule_time(local_time, zone, fold)
        if due <= stamp(self.clock()):
            raise ReminderError("Choose a reminder time in the future")
        if commitment_id is not None:
            if (not isinstance(commitment_id, str) or len(commitment_id) > 128
                    or self.active_commitments is None or commitment_id not in self.active_commitments()):
                raise ReminderError("Choose an existing unfinished commitment ID")
        return title.strip(), due, fold

    def create(self, title, local_time, zone, *, fold=None, commitment_id=None):
        title, due, fold = self._validate(title, local_time, zone, fold, commitment_id)
        now, identity = stamp(self.clock()), str(uuid4())
        with self.db() as conn:
            conn.execute("""INSERT INTO reminders
                (id,title,due_at,timezone,local_time,fold,commitment_id,state,revision,created_at,updated_at,delivery_id)
                VALUES (?,?,?,?,?,?,?,'scheduled',1,?,?,?)""",
                (identity, title, due, zone, local_time, fold, commitment_id, now, now, str(uuid4())))
            result = public(self._find(conn, identity))
        _notify_native_schedule_changed()
        return result

    def read(self, identity):
        with self.db() as conn:
            return public(self._find(conn, identity))

    def list(self, offset=0):
        if type(offset) is not int or not 0 <= offset <= 10**9:
            raise ReminderError("Use a nonnegative numeric offset")
        with self.db() as conn:
            rows = conn.execute("SELECT * FROM reminders ORDER BY due_at, id LIMIT 51 OFFSET ?", (offset,)).fetchall()
            return {"reminders": [public(row) for row in rows[:50]],
                    "next_offset": offset + 50 if len(rows) > 50 else None}

    def next_wake(self):
        """Expose time only, including retry after an unacknowledged lease."""
        with self.db() as conn:
            value = conn.execute("""SELECT MIN(CASE WHEN state='leased'
                THEN COALESCE(lease_until,due_at) ELSE due_at END)
                FROM reminders WHERE state IN ('scheduled','leased')""").fetchone()[0]
        return {"wake_at": value}

    def spoken_list(self):
        """Bounded upcoming/overdue schedules, excluding finished history."""
        with self.db() as conn:
            rows = conn.execute("""SELECT * FROM reminders WHERE state IN ('scheduled','leased')
                ORDER BY due_at,id LIMIT 6""").fetchall()
            return {"reminders": [public(row) for row in rows[:5]], "has_more": len(rows) > 5}

    def _find_title(self, conn, title):
        if not isinstance(title, str) or not 1 <= len(title.strip()) <= 240 or not title.isprintable():
            raise ReminderError("Use a reminder title with 1 to 240 printable characters")
        title = title.strip()
        # Either utterance may acquire terminal ASR punctuation. Refuse all collisions.
        canonical = title.rstrip('.!? ')
        if not canonical:
            raise ReminderError("Use words in the reminder title; review punctuation-only titles in Reminders")
        rows = conn.execute("SELECT * FROM reminders WHERE rtrim(title, '.!? ') COLLATE NOCASE = ? LIMIT 2",
                            (canonical,)).fetchall()
        if not rows:
            raise ReminderError("No reminder matches that exact title. Nothing was changed.", 404)
        if len(rows) != 1:
            raise ReminderError("More than one reminder matches. Use Reminders to choose the exact one; nothing was changed.", 409)
        return rows[0]

    def read_title(self, title):
        with self.db() as conn:
            return public(self._find_title(conn, title))

    def cancel_title(self, title):
        # Selection and state change share BEGIN IMMEDIATE: no lookup/update race.
        with self.db() as conn:
            row = self._find_title(conn, title)
            if row['state'] == 'cancelled':
                return public(row)
            self._editable(conn, row['id'], row['revision'])
            self._cancel(conn, row['id'])
            result = public(self._find(conn, row['id']))
        _notify_native_schedule_changed()
        return result

    def _editable(self, conn, identity, revision):
        revision_value(revision)
        row = self._find(conn, identity)
        if row["revision"] != revision or row["state"] in {"delivered", "cancelled"}:
            raise ReminderError("Reminder changed or finished; reload it before trying again", 409)
        return row

    def edit(self, identity, revision, title, local_time, zone, *, fold=None):
        with self.db() as conn:
            row = self._editable(conn, identity, revision)
            title, due, fold = self._validate(title, local_time, zone, fold, row["commitment_id"])
            conn.execute("""UPDATE reminders SET title=?, due_at=?, timezone=?, local_time=?, fold=?,
                state='scheduled', revision=revision+1, updated_at=?, delivery_id=?,
                lease_hash=NULL, lease_until=NULL, consumer=NULL WHERE id=?""",
                (title, due, zone, local_time, fold, stamp(self.clock()), str(uuid4()), identity))
            result = public(self._find(conn, identity))
        _notify_native_schedule_changed()
        return result

    def cancel(self, identity, revision):
        with self.db() as conn:
            self._editable(conn, identity, revision)
            self._cancel(conn, identity)
            result = public(self._find(conn, identity))
        _notify_native_schedule_changed()
        return result

    def _cancel(self, conn, identity):
        conn.execute("""UPDATE reminders SET state='cancelled', revision=revision+1,
            updated_at=?, lease_hash=NULL, lease_until=NULL, consumer=NULL WHERE id=?""",
            (stamp(self.clock()), identity))

    def claim(self, consumer):
        """At-least-once delivery: clients deduplicate the stable delivery_id."""
        from datetime import timedelta
        now = self.clock()
        with self.db() as conn:
            rows = conn.execute("""SELECT * FROM reminders WHERE due_at<=? AND
                (state='scheduled' OR (state='leased' AND lease_until<=?)) ORDER BY due_at,id LIMIT 10""",
                (stamp(now), stamp(now))).fetchall()
            active = self.active_commitments() if any(row["commitment_id"] for row in rows) else None
            result = []
            for row in rows:
                if row["commitment_id"] and row["commitment_id"] not in active:
                    self._cancel(conn, row["id"])
                    continue
                token, until = secrets.token_urlsafe(32), stamp(now + timedelta(seconds=60))
                conn.execute("""UPDATE reminders SET state='leased', revision=revision+1,
                    updated_at=?, lease_hash=?, lease_until=?, consumer=? WHERE id=?""",
                    (stamp(now), _hash(token), until, consumer, row["id"]))
                result.append({**public(self._find(conn, row["id"])), "lease_token": token, "lease_until": until})
            return {"deliveries": result}

    def acknowledge(self, identity, consumer, delivery_id, token):
        if not isinstance(token, str) or not 1 <= len(token) <= 128 or not token.isascii():
            raise ReminderError("Provide the delivery lease token")
        with self.db() as conn:
            row = self._find(conn, identity)
            if (row["delivery_id"] != delivery_id or row["consumer"] != consumer or not row["lease_hash"]
                    or not hmac.compare_digest(row["lease_hash"], _hash(token))):
                raise ReminderError("Delivery lease changed; do not acknowledge stale work", 409)
            if row["state"] == "delivered":
                return public(row)
            if row["state"] != "leased" or row["lease_until"] <= stamp(self.clock()):
                raise ReminderError("Delivery lease expired; claim pending work again", 409)
            if row["commitment_id"] and row["commitment_id"] not in self.active_commitments():
                self._cancel(conn, identity)
            else:
                now = stamp(self.clock())
                conn.execute("""UPDATE reminders SET state='delivered', revision=revision+1,
                    updated_at=?, delivered_at=?, lease_until=NULL WHERE id=?""", (now, now, identity))
            return public(self._find(conn, identity))
