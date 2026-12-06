"""Owner-requested background coding jobs; generation never blocks the chat route."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import threading
from uuid import uuid4
from flask import current_app, g, request, has_request_context
import auth
import code_engine
import skill_agent

_pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix='sora-coding')
_slots = threading.BoundedSemaphore(2)
_epoch = uuid4().hex


def table(conn):
    conn.execute('''CREATE TABLE IF NOT EXISTS coding_jobs (
        id TEXT PRIMARY KEY, request TEXT, module_hint TEXT, activate INTEGER,
        epoch TEXT, state TEXT, result TEXT, created_at TEXT)''')


def read(directory, job_id=None):
    with code_engine.CodeStore(directory).db() as conn:
        table(conn)
        row = conn.execute('SELECT * FROM coding_jobs WHERE id=?', (job_id,)).fetchone() if job_id else conn.execute(
            'SELECT * FROM coding_jobs ORDER BY created_at DESC,rowid DESC LIMIT 1').fetchone()
        if row is None:
            return None
        value = dict(row)
        value['result'] = json.loads(value['result']) if value['result'] else None
        if value['epoch'] != _epoch and value['state'] in {'queued', 'running'}:
            value['state'] = 'interrupted'
        value.pop('epoch')
        return value


def _update(directory, job_id, state, result=None):
    with code_engine.CodeStore(directory).db() as conn:
        table(conn)
        conn.execute('UPDATE coding_jobs SET state=?,result=? WHERE id=? AND epoch=?',
                     (state, code_engine.encode(result) if result is not None else None, job_id, _epoch))


def submit(text, *, activate=True, module=None):
    if not isinstance(text, str) or not text.strip() or len(text) > 1200 or type(activate) is not bool:
        raise code_engine.CodingError('Describe a coding task within 1,200 characters.')
    directory = skill_agent.owner_directory()
    if not has_request_context():
        raise code_engine.CodingError('Start background coding from an authenticated owner request.', 403)
    if module is not None:
        code_engine.identity(module)
        previous = code_engine.CodeStore(directory).read(module)
        if previous is None:
            raise code_engine.CodingError('Learn a coding module before requesting an improvement.', 409)
        expected_digest = previous['digest']
    else:
        expected_digest = None
    token = request.headers.get('Authorization', '')[7:].strip()
    user_id = g.user_id
    application = current_app._get_current_object()
    job_id = str(uuid4())
    admitted = False
    try:
        with code_engine.CodeStore(directory).db() as conn:
            table(conn)
            existing = conn.execute('''SELECT id,state FROM coding_jobs WHERE request=? AND module_hint IS ?
                AND activate=? AND epoch=? AND state IN ('queued','running') LIMIT 1''',
                (text, module, int(activate), _epoch)).fetchone()
            if existing:
                return {'job_id': existing['id'], 'state': existing['state'], 'deduplicated': True,
                        'reply': 'That coding request is already in progress. Ask “How is my coding task?” for progress.'}
            if not _slots.acquire(blocking=False):
                raise code_engine.CodingError('Two coding jobs are already admitted. Ask for progress before adding another.', 429)
            admitted = True
            conn.execute('INSERT INTO coding_jobs VALUES (?,?,?,?,?,?,?,?)',
                         (job_id, text, module, int(activate), _epoch, 'queued', None, datetime.now(timezone.utc).isoformat()))
        def work():
            try:
                with application.app_context():
                    g.user_id = user_id;g.user_data_dir = directory;g.skill_owner_authorized = True
                    def check():
                        identity, user = auth.get_user_by_token(token)
                        if identity != user_id or not user or user.get('status') != 'active' or user.get('account_type') != auth.LOCAL_SINGLE_DEVICE_ACCOUNT_TYPE:
                            raise code_engine.CodingError('The coding owner session changed. No new code will be activated.', 403)
                        if skill_agent.owner_directory() != directory:
                            raise code_engine.CodingError('The coding account changed.', 403)
                        if expected_digest is not None:
                            active = code_engine.CodeStore(directory).read(module)
                            if active is None or active['digest'] != expected_digest:
                                raise code_engine.CodingError('The active module changed while the improvement was queued.', 409)
                    check();_update(directory, job_id, 'running')
                    result = code_engine.learn_request(code_engine.CodeStore(directory), text,
                        activate=activate, module=module, authority=check)
                    _update(directory, job_id, 'completed' if result['ok'] else 'unsupported' if result.get('unsupported') else 'failed', result)
            except code_engine.CodingError as error:
                _update(directory, job_id, 'failed', {'ok': False, 'error': str(error), 'active_changed': False})
            except Exception:
                _update(directory, job_id, 'failed', {'ok': False, 'error': 'Coding or result tracking was interrupted. Inspect active modules before retrying.', 'active_changed': None})
            finally:
                _slots.release()
        _pool.submit(work)
    except Exception:
        if admitted:
            _slots.release()
        raise
    return {'job_id': job_id, 'state': 'queued', 'reply': "I've started writing and testing that coding skill. Ask “How is my coding task?” for progress."}


def working_code(directory, latest):
    result = (latest or {}).get('result') or {}
    module = (result.get('candidate') or {}).get('module') or result.get('module') or (latest or {}).get('module_hint')
    store = code_engine.CodeStore(directory)
    if module:
        active = store.read(module)
        if active is not None:
            return active
    modules = store.list_active()['modules']
    return store.read(modules[0]['module']) if modules else None


def progress(value):
    if value is None:
        return 'You have no coding tasks yet. Ask me to learn a coding skill.'
    state = value['state']
    if state in {'queued', 'running'}:
        return "I'm still writing and testing that skill. Your current working code is kept until the candidate passes."
    if state == 'interrupted':
        return 'That coding task was interrupted when the app stopped. It was not automatically restarted; ask me to retry it.'
    result = value['result'] or {}
    if state == 'completed':
        candidate = result['candidate']
        return (f"I wrote {candidate['module']} version {candidate['version']} and it passed {candidate['report']['case_count']} examples. "
                + ('This job activated it after testing. Ask me to use the current tested skill.' if result.get('active_changed') else 'This job saved it without activation.'))
    if state == 'unsupported':
        return result.get('reason', 'That task needs capabilities outside the current code sandbox.')
    return result.get('error', "The candidate did not pass its tests, so I kept your working code.")
