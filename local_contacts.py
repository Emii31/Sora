"""Owner-selected contacts only; no OS address-book access or bulk import."""
from contextlib import closing, contextmanager
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import time
import unicodedata

from local_phone_actions import PhoneActionError, PhoneActionStore, payload, uuid_value

MAX_ACTIVE = 200
PAGE_SIZE = 50
MAX_MATCHES = 10


def text(value, label):
    if not isinstance(value, str):
        raise PhoneActionError(f'{label} must be text.')
    value = value.strip()
    if not value or len(value)>80 or not value.isprintable():
        raise PhoneActionError(f'{label} must contain 1–80 printable characters.')
    return value


def key(value):
    return ' '.join(unicodedata.normalize('NFKC', value).casefold().split())


def details(display_name, number, aliases):
    name = text(display_name, 'Contact name')
    payload('call', number, '')
    if not isinstance(aliases, list) or len(aliases)>8:
        raise PhoneActionError('Use up to eight explicit contact aliases.')
    seen, normalized = {key(name)}, []
    for alias in aliases:
        alias = text(alias, 'Alias')
        if key(alias) not in seen:
            seen.add(key(alias)); normalized.append(alias)
    return {'display_name': name, 'number': number, 'aliases': normalized}


def public(row):
    value = {field: row[field] for field in ('id','revision','created_at','updated_at')}
    value['deleted'] = bool(row['deleted'])
    if not value['deleted']:
        value.update(display_name=row['display_name'], number=row['number'], aliases=json.loads(row['aliases']))
    return value


def revision_value(value):
    if type(value) is not int or not 1<=value<2**63-1:
        raise PhoneActionError('Supply the current positive integer contact revision.')
    return value


class ContactStore:
    def __init__(self, directory, clock=None):
        self.path = Path(directory)/'selected_contacts.sqlite3'
        self.clock = clock or time.time

    @contextmanager
    def db(self):
        if self.path.is_symlink():
            raise PhoneActionError('Selected contact storage is unavailable.',503)
        try:
            descriptor = os.open(self.path, os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
        except FileExistsError:
            pass
        else:
            os.close(descriptor)
        with closing(sqlite3.connect(self.path,timeout=10)) as conn, conn:
            conn.row_factory = sqlite3.Row
            conn.execute('BEGIN IMMEDIATE')
            conn.execute('''CREATE TABLE IF NOT EXISTS contacts (
                id TEXT PRIMARY KEY, creation_hash TEXT NOT NULL, display_name TEXT NOT NULL,
                number TEXT NOT NULL, aliases TEXT NOT NULL, revision INTEGER NOT NULL,
                deleted INTEGER NOT NULL, created_at INTEGER NOT NULL, updated_at INTEGER NOT NULL)''')
            yield conn

    def _find(self, conn, identity):
        uuid_value(identity)
        row = conn.execute('SELECT * FROM contacts WHERE id=?',(identity,)).fetchone()
        if row is None:
            raise PhoneActionError('Selected contact not found.',404)
        return row

    def create(self, request_id, display_name, number, aliases):
        uuid_value(request_id)
        value = details(display_name, number, aliases)
        digest = hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,
                                          separators=(',',':')).encode('utf-8')).hexdigest()
        with self.db() as conn:
            existing = conn.execute('SELECT * FROM contacts WHERE id=?',(request_id,)).fetchone()
            if existing:
                if existing['creation_hash']!=digest:
                    raise PhoneActionError('That UUID already belongs to a different contact import.',409)
                return public(existing), False
            if conn.execute('SELECT COUNT(*) FROM contacts WHERE deleted=0').fetchone()[0]>=MAX_ACTIVE:
                raise PhoneActionError('The selected-contact limit is reached; remove an entry first.',429)
            now = int(self.clock())
            conn.execute('INSERT INTO contacts VALUES (?,?,?,?,?,1,0,?,?)',
                (request_id,digest,value['display_name'],number,json.dumps(value['aliases'],ensure_ascii=False),now,now))
            return public(self._find(conn,request_id)), True

    def read(self, identity):
        with self.db() as conn:
            return public(self._find(conn,identity))

    def list(self, offset=0):
        if type(offset) is not int or not 0<=offset<=999999999:
            raise PhoneActionError('Use a nonnegative numeric offset.')
        with self.db() as conn:
            rows = conn.execute('SELECT * FROM contacts WHERE deleted=0 ORDER BY rowid LIMIT ? OFFSET ?',
                                (PAGE_SIZE+1,offset)).fetchall()
        return {'contacts':[public(row) for row in rows[:PAGE_SIZE]],
                'next_offset':offset+PAGE_SIZE if len(rows)>PAGE_SIZE else None}

    def edit(self, identity, revision, display_name, number, aliases):
        revision_value(revision)
        value = details(display_name,number,aliases)
        with self.db() as conn:
            row = self._find(conn,identity)
            if row['deleted'] or revision!=row['revision']:
                raise PhoneActionError('The contact changed or was removed; reload it.',409)
            conn.execute('UPDATE contacts SET display_name=?,number=?,aliases=?,revision=revision+1,updated_at=? WHERE id=?',
                         (value['display_name'],number,json.dumps(value['aliases'],ensure_ascii=False),int(self.clock()),identity))
            return public(self._find(conn,identity))

    def delete(self, identity, revision):
        revision_value(revision)
        with self.db() as conn:
            row = self._find(conn,identity)
            if revision!=row['revision'] or row['deleted']:
                raise PhoneActionError('The contact changed or was removed; reload it.',409)
            conn.execute("UPDATE contacts SET display_name='',number='',aliases='[]',deleted=1,revision=revision+1,updated_at=? WHERE id=?",
                         (int(self.clock()),identity))
            return public(self._find(conn,identity))

    def _matching(self, conn, query):
        normalized = key(text(query,'Contact query'))
        rows = conn.execute('SELECT * FROM contacts WHERE deleted=0 ORDER BY rowid').fetchall()
        return [row for row in rows if normalized in {key(row['display_name']),*[key(a) for a in json.loads(row['aliases'])]}]

    def lookup(self, query):
        with self.db() as conn:
            rows = self._matching(conn,query)
        return {'resolution':'none' if not rows else 'single' if len(rows)==1 else 'ambiguous',
                'candidates':[{'id':row['id'],'revision':row['revision'],'display_name':row['display_name'],
                               'number_hint':'…'+row['number'][-4:]} for row in rows[:MAX_MATCHES]],
                'truncated':len(rows)>MAX_MATCHES}

    def resolve(self, identity, revision, query=None):
        revision_value(revision)
        with self.db() as conn:
            row = self._find(conn,identity)
            if row['deleted']:
                raise PhoneActionError('Selected contact was removed.',404)
            if row['revision']!=revision:
                raise PhoneActionError('Selected contact changed; look it up again.',409)
            if query is not None:
                matches = self._matching(conn,query)
                if len(matches)!=1 or matches[0]['id']!=identity:
                    raise PhoneActionError('The name does not identify one saved contact. Ask the owner to choose explicitly.',409)
            return public(row)


def prepare_contact_request(directory, request_id, kind, message, contact_id, contact_revision, query=None):
    selected = ContactStore(directory).resolve(contact_id,contact_revision,query)
    # Snapshot the selected revision; later contact edits never retarget a draft.
    return PhoneActionStore(directory).create(request_id,kind,selected['number'],message,
                                              recipient_label=selected['display_name'])
