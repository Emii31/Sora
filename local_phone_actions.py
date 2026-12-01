"""Durable phone-local call/SMS previews; release means handoff, never sent."""
from contextlib import closing, contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import time
from uuid import UUID

LIFETIME_SECONDS = 600
MAX_ACTIVE = 50
PAGE_SIZE = 50


class PhoneActionError(ValueError):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


def uuid_value(value):
    try:
        if not isinstance(value, str) or str(UUID(value)) != value:
            raise ValueError()
    except ValueError:
        raise PhoneActionError('Use a canonical request UUID.') from None
    return value


def payload(kind, number, message=''):
    if kind not in ('call', 'sms') or not isinstance(kind, str):
        raise PhoneActionError('Choose call or sms.')
    if not isinstance(number, str) or not re.fullmatch(r'\+[1-9][0-9]{6,14}', number):
        raise PhoneActionError('Provide the exact international number, including + and country code.')
    if not isinstance(message, str):
        raise PhoneActionError('Message must be text.')
    try:
        valid = len(message) <= 1000 and len(message.encode('utf-8')) <= 4000
    except UnicodeError:
        valid = False
    if (not valid or any(not ch.isprintable() and ch != '\n' for ch in message)
            or (kind == 'call' and message != '') or (kind == 'sms' and not message.strip())):
        raise PhoneActionError('Use a nonblank SMS of up to 1,000 characters; calls have no message.')
    return {'kind': kind, 'number': number, 'message': message}


def checksum(row):
    value = {'id': row['id'], 'expires_at': row['expires_at'],
             **payload(row['kind'], row['number'], row['message'])}
    if 'recipient_label' in row.keys() and row['recipient_label']:
        value['recipient_label'] = row['recipient_label']
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False).encode('utf-8')).hexdigest()


def public(row):
    if checksum(row) != row['digest']:
        raise PhoneActionError('Phone request integrity check failed; nothing was released.', 409)
    return {key: row[key] for key in ('id', 'kind', 'number', 'message', 'digest', 'state',
                                     'revision', 'created_at', 'expires_at', 'released_at', 'recipient_label')}


class PhoneActionStore:
    def __init__(self, directory, clock=None):
        self.path = Path(directory) / 'local_phone_actions.sqlite3'
        self.clock = clock or time.time

    @contextmanager
    def db(self):
        if self.path.is_symlink():
            raise PhoneActionError('Phone action storage is unavailable.', 503)
        try:
            fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            pass
        else:
            os.close(fd)
        with closing(sqlite3.connect(self.path, timeout=10)) as conn, conn:
            conn.row_factory = sqlite3.Row
            conn.execute('BEGIN IMMEDIATE')
            conn.execute('''CREATE TABLE IF NOT EXISTS phone_actions (
                id TEXT PRIMARY KEY, kind TEXT NOT NULL, number TEXT NOT NULL,
                message TEXT NOT NULL, digest TEXT NOT NULL, state TEXT NOT NULL,
                revision INTEGER NOT NULL, created_at INTEGER NOT NULL,
                expires_at INTEGER NOT NULL, released_at INTEGER)''')
            if 'recipient_label' not in {row['name'] for row in conn.execute('PRAGMA table_info(phone_actions)')}:
                conn.execute("ALTER TABLE phone_actions ADD COLUMN recipient_label TEXT NOT NULL DEFAULT ''")
            conn.execute('CREATE INDEX IF NOT EXISTS phone_action_expiry ON phone_actions(state,expires_at)')
            conn.execute("UPDATE phone_actions SET state='expired',revision=revision+1 "
                         "WHERE state IN ('draft','confirmed') AND expires_at<=?", (int(self.clock()),))
            yield conn

    def _find(self, conn, identity):
        uuid_value(identity)
        row = conn.execute('SELECT * FROM phone_actions WHERE id=?', (identity,)).fetchone()
        if row is None:
            raise PhoneActionError('Phone request not found.', 404)
        public(row)  # Refuse corrupted payloads rather than handing out an old digest.
        return row

    def create(self, request_id, kind, number, message='', *, recipient_label=''):
        identity = uuid_value(request_id)
        details = payload(kind, number, message)
        if not isinstance(recipient_label,str) or len(recipient_label)>80 or (recipient_label and not recipient_label.isprintable()):
            raise PhoneActionError('Use a printable recipient label of up to 80 characters.')
        details['recipient_label'] = recipient_label
        with self.db() as conn:
            row = conn.execute('SELECT * FROM phone_actions WHERE id=?', (identity,)).fetchone()
            if row:
                if any(row[key] != value for key, value in details.items()):
                    raise PhoneActionError('That request UUID is already bound to different content.', 409)
                return public(row), False
            if conn.execute("SELECT COUNT(*) FROM phone_actions WHERE state IN ('draft','confirmed')").fetchone()[0] >= MAX_ACTIVE:
                raise PhoneActionError('Review or cancel pending phone requests first.', 429)
            now = int(self.clock())
            expires = now + LIFETIME_SECONDS
            digest = checksum({'id': identity, 'expires_at': expires, **details})
            conn.execute("""INSERT INTO phone_actions
                (id,kind,number,message,digest,state,revision,created_at,expires_at,released_at,recipient_label)
                VALUES (?,?,?,?,?,'draft',1,?,?,NULL,?)""",
                         (identity, kind, number, message, digest, now, expires, recipient_label))
            return public(self._find(conn, identity)), True

    def read(self, identity):
        with self.db() as conn:
            return public(self._find(conn, identity))

    def list(self, offset=0):
        if type(offset) is not int or not 0 <= offset <= 999999999:
            raise PhoneActionError('Use a nonnegative numeric offset.')
        with self.db() as conn:
            rows = conn.execute('SELECT * FROM phone_actions ORDER BY rowid DESC LIMIT ? OFFSET ?',
                                (PAGE_SIZE+1, offset)).fetchall()
        return {'requests': [public(row) for row in rows[:PAGE_SIZE]],
                'next_offset': offset+PAGE_SIZE if len(rows)>PAGE_SIZE else None}

    def pending(self):
        with self.db() as conn:
            rows = conn.execute("SELECT * FROM phone_actions WHERE state IN ('draft','confirmed') ORDER BY rowid").fetchall()
            return {'requests': [public(row) for row in rows]}

    def transition(self, identity, action, revision, digest=None):
        if action not in ('confirm', 'cancel', 'release'):
            raise PhoneActionError('Unsupported phone request action.')
        if type(revision) is not int or not 1 <= revision < 2**63-1:
            raise PhoneActionError('Provide the current positive integer revision.')
        with self.db() as conn:
            row = self._find(conn, identity)
            if action != 'cancel' and (not isinstance(digest, str) or digest != row['digest']):
                raise PhoneActionError('The preview digest changed; reload the exact request.', 409)
            if action == 'release' and row['state'] == 'released':
                # Lost-response retry never hands an intent out twice.
                return {'request': public(row), 'released': False, 'descriptor': None}
            if action == 'confirm' and row['state'] == 'confirmed' and revision == row['revision']-1:
                return {'request': public(row)}
            if revision != row['revision']:
                raise PhoneActionError('The request changed; reload it before continuing.', 409)
            if row['state'] not in ('draft', 'confirmed'):
                raise PhoneActionError('This phone request is no longer actionable.', 409)
            if action == 'confirm' and row['state'] != 'draft':
                return {'request': public(row)}
            if action == 'release' and row['state'] != 'confirmed':
                raise PhoneActionError('Review and confirm this exact request before handoff.', 409)
            target = {'confirm': 'confirmed', 'cancel': 'cancelled', 'release': 'released'}[action]
            conn.execute('UPDATE phone_actions SET state=?,revision=revision+1,released_at=? WHERE id=?',
                         (target, int(self.clock()) if action=='release' else None, identity))
            result = {'request': public(self._find(conn, identity))}
            if action == 'release':
                result.update(released=True, descriptor=payload(row['kind'], row['number'], row['message']))
            return result
