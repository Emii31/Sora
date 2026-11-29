"""Account-local durable chat work queue; no model or application imports.

Delivery is at least once: a crash after memory writes but before acknowledgment
can replay a batch. Failed work is retained for inspection instead of discarded.
One active backend process owns a given account database.
"""
import json
import os
import sqlite3
from contextlib import contextmanager


class PendingMemory:
    def __init__(self, path):
        self.path = path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS work (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                payload TEXT NOT NULL,
                state TEXT NOT NULL DEFAULT 'pending',
                attempts INTEGER NOT NULL DEFAULT 0,
                error TEXT NOT NULL DEFAULT '')""")
            # In-flight rows belong to the previous process after a restart.
            db.execute("UPDATE work SET state='pending' WHERE state='running'")
        os.chmod(path, 0o600)

    @contextmanager
    def _connect(self):
        connection = sqlite3.connect(self.path, timeout=10)
        try:
            with connection:
                yield connection
        finally:
            connection.close()

    def enqueue(self, entry):
        with self._connect() as db:
            db.execute("INSERT INTO work(payload) VALUES (?)",
                       (json.dumps(entry, ensure_ascii=False),))

    def count(self):
        with self._connect() as db:
            return db.execute("SELECT count(*) FROM work WHERE state='pending'").fetchone()[0]

    def claim(self, limit):
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            rows = db.execute("SELECT id, payload FROM work WHERE state='pending' ORDER BY id LIMIT ?",
                              (limit,)).fetchall()
            db.executemany("UPDATE work SET state='running', attempts=attempts+1 WHERE id=?",
                           [(row[0],) for row in rows])
        return [(identifier, json.loads(payload)) for identifier, payload in rows]

    def acknowledge(self, identifiers):
        with self._connect() as db:
            db.executemany("DELETE FROM work WHERE id=? AND state='running'",
                           [(identifier,) for identifier in identifiers])

    def retry(self, identifiers, error, max_attempts):
        with self._connect() as db:
            db.executemany("""UPDATE work SET state=CASE WHEN attempts>=? THEN 'failed'
                ELSE 'pending' END, error=? WHERE id=? AND state='running'""",
                [(max_attempts, error, identifier) for identifier in identifiers])

    def failed_count(self):
        with self._connect() as db:
            return db.execute("SELECT count(*) FROM work WHERE state='failed'").fetchone()[0]

    def status(self):
        with self._connect() as db:
            counts = dict(db.execute("SELECT state, count(*) FROM work GROUP BY state"))
        return {state: counts.get(state, 0) for state in ("pending", "running", "failed")}

    def requeue_failed(self):
        with self._connect() as db:
            return db.execute("UPDATE work SET state='pending', attempts=0, error='' WHERE state='failed'").rowcount
