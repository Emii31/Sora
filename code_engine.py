"""Versioned executable task modules: generate, test, repair, activate, run and roll back.

Generated JavaScript is only sent to Android's separate-process sandbox. It is
never evaluated by Python or given app files, credentials or device-action tools.
"""
from contextlib import closing, contextmanager
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sqlite3
import threading
import difflib

_coding_job = threading.Lock()


class CodingError(ValueError):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


class CodingDraftError(CodingError):
    """A malformed candidate the model may repair, rather than unavailable infrastructure."""


def encode(value):
    try:
        return json.dumps(value, ensure_ascii=True, allow_nan=False, sort_keys=True, separators=(',', ':'))
    except (ValueError, TypeError, RecursionError):
        raise CodingError('Use bounded JSON inputs and expected outputs.') from None


def bounded(value, limit=8192):
    if len(encode(value).encode()) > limit:
        raise CodingError('Coding input exceeds its size limit.')
    pending = [(value, 0)]
    while pending:
        item, depth = pending.pop()
        if depth > 32:
            raise CodingError('Keep coding JSON nesting within 32 levels.')
        if isinstance(item, dict):
            if any(not isinstance(key, str) for key in item):
                raise CodingError('JSON object keys must be strings.')
            pending.extend((child, depth + 1) for child in item.values())
        elif isinstance(item, list):
            pending.extend((child, depth + 1) for child in item)
        elif type(item) not in (str, int, float, bool, type(None)):
            raise CodingError('Use JSON values only.')
    return value


def examples(value):
    if not isinstance(value, list) or not 1 <= len(value) <= 24:
        raise CodingError('Supply 1–24 input/output examples; existing regression examples are retained.')
    for case in value:
        if not isinstance(case, dict) or set(case) != {'input', 'output'}:
            raise CodingError('Each example needs exactly input and output.')
        bounded(case, 2048)
    return value


def identity(value):
    if not isinstance(value, str) or not re.fullmatch('[a-z][a-z0-9-]{0,47}', value):
        raise CodingError('Use a lowercase coding-module ID, up to 48 characters.')
    return value


def same_json(left, right):
    if type(left) in (int, float) and type(right) in (int, float):
        return (type(left) is int or math.isfinite(left)) and (type(right) is int or math.isfinite(right)) and left == right
    if type(left) != type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(same_json(left[k], right[k]) for k in left)
    if isinstance(left, list):
        return len(left) == len(right) and all(same_json(a, b) for a, b in zip(left, right))
    return left == right


def run_source(source, value):
    if not isinstance(source, str) or not 1 <= len(source.encode('utf-8')) <= 16384:
        raise CodingError('Generated source is empty or exceeds 16 KB.')
    bounded(value)
    # Indirect eval keeps generated source outside the wrapper lexical scope.
    # Expected outputs are NEVER sent to this execution environment.
    script = ('(()=>{"use strict";const stringify=JSON.stringify.bind(JSON),parse=JSON.parse.bind(JSON);'
              'const fn=(0,eval)("("+' + encode(source) + '+")");'
              'if(typeof fn!=="function")throw Error("Expected a function");'
              'return stringify(fn(parse(' + encode(encode(value)) + ')));})()')
    try:
        from java import jclass
        raw = str(jclass('com.miru.companion.PhoneCodeSandbox').evaluate(script))
    except Exception as error:
        detail = str(error).splitlines()[0][:200]
        raise CodingError('Isolated code execution failed: ' + detail, 503) from None
    try:
        if len(raw.encode('utf-8')) > 16384:
            raise ValueError()
        result = json.loads(raw, parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
        return bounded(result, 16384)
    except (ValueError, RecursionError):
        raise CodingError('The generated function did not return bounded JSON.') from None


def test_source(source, cases, runner=None):
    runner = runner or run_source
    failures = []
    for index, case in enumerate(examples(cases)):
        try:
            actual = runner(source, case['input'])
            if not same_json(actual, case['output']):
                failures.append({'case': index, 'reason': 'wrong_output', 'input': case['input'],
                                 'expected': case['output'], 'actual': bounded(actual)})
        except CodingError as error:
            failures.append({'case': index, 'reason': 'execution_failed', 'message': str(error)})
            if error.status == 503:
                break
    return {'passed': not failures, 'case_count': len(cases), 'failures': failures}


class CodeStore:
    def __init__(self, directory):
        self.path = Path(directory) / 'coding.sqlite3'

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
            conn.execute('BEGIN IMMEDIATE')
            conn.execute('''CREATE TABLE IF NOT EXISTS code_versions (
                module TEXT, version INTEGER, digest TEXT, task TEXT, source TEXT,
                cases TEXT, report TEXT, created_at TEXT, PRIMARY KEY(module,version), UNIQUE(module,digest))''')
            conn.execute('''CREATE TABLE IF NOT EXISTS code_active (
                module TEXT PRIMARY KEY, version INTEGER, revision INTEGER NOT NULL)''')
            conn.execute('''CREATE TABLE IF NOT EXISTS code_selections (
                module TEXT, revision INTEGER, version INTEGER, previous_version INTEGER,
                selected_at TEXT, PRIMARY KEY(module,revision))''')
            yield conn

    def _row(self, conn, module, version):
        row = conn.execute('SELECT * FROM code_versions WHERE module=? AND version=?', (identity(module), version)).fetchone()
        if row is None:
            raise CodingError('Coding-module version not found.', 404)
        value = dict(row)
        value['cases'], value['report'] = json.loads(value['cases']), json.loads(value['report'])
        return value

    def read(self, module, version=None):
        with self.db() as conn:
            control = conn.execute('SELECT * FROM code_active WHERE module=?', (identity(module),)).fetchone()
            if version is None:
                if control is None or control['version'] is None:
                    return None
                version = control['version']
            return {**self._row(conn, module, version), 'control_revision': control['revision'] if control else 0}

    def state(self, module):
        with self.db() as conn:
            row = conn.execute('SELECT * FROM code_active WHERE module=?', (identity(module),)).fetchone()
            return dict(row) if row else {'module': module, 'version': None, 'revision': 0}

    def list_active(self):
        with self.db() as conn:
            rows = conn.execute('''SELECT v.module,v.version,v.digest,v.task FROM code_active a
                JOIN code_versions v ON a.module=v.module AND a.version=v.version
                ORDER BY v.created_at DESC,v.module LIMIT 26''').fetchall()
            return {'modules': [dict(row) for row in rows[:25]], 'has_more': len(rows) > 25}

    def rollback_target(self, module):
        with self.db() as conn:
            active = conn.execute('SELECT * FROM code_active WHERE module=?', (identity(module),)).fetchone()
            if active is None:
                raise CodingError('No coding module is active.', 409)
            previous = conn.execute('''SELECT previous_version FROM code_selections WHERE module=?
                AND version=? AND previous_version IS NOT NULL AND previous_version!=version
                ORDER BY revision DESC LIMIT 1''', (module, active['version'])).fetchone()
            if previous is None:
                raise CodingError('This module has no earlier active version to restore.', 409)
            return {**self._row(conn, module, previous['previous_version']), 'control_revision': active['revision']}

    def save_tested(self, module, task, source, cases, report, expected_revision):
        identity(module)
        if not report.get('passed') or report.get('case_count') != len(cases):
            raise CodingError('Only a fully tested candidate can be saved.')
        content = {'task': task, 'source': source, 'cases': examples(cases)}
        digest = hashlib.sha256(encode(content).encode()).hexdigest()
        with self.db() as conn:
            control = conn.execute('SELECT * FROM code_active WHERE module=?', (module,)).fetchone()
            if (control['revision'] if control else 0) != expected_revision:
                raise CodingError('Active code changed during learning; rerun against the current version.', 409)
            old = conn.execute('SELECT version FROM code_versions WHERE module=? AND digest=?', (module, digest)).fetchone()
            if old:
                version = old['version']
            else:
                version = conn.execute('SELECT COALESCE(MAX(version),0)+1 FROM code_versions WHERE module=?', (module,)).fetchone()[0]
                conn.execute('INSERT INTO code_versions VALUES (?,?,?,?,?,?,?,?)',
                             (module, version, digest, task, source, encode(cases), encode(report), datetime.now(timezone.utc).isoformat()))
            return self._row(conn, module, version)

    def select(self, module, version, digest, expected_revision):
        if type(version) is not int or version < 1 or type(expected_revision) is not int or expected_revision < 0:
            raise CodingError('Use an exact positive version and nonnegative integer revision.')
        with self.db() as conn:
            row = self._row(conn, module, version)
            if row['digest'] != digest or not row['report']['passed']:
                raise CodingError('The exact tested source digest is required.', 409)
            control = conn.execute('SELECT * FROM code_active WHERE module=?', (module,)).fetchone()
            current = control['revision'] if control else 0
            if current != expected_revision:
                raise CodingError('Coding-module selection changed; reload before applying.', 409)
            revision = current + 1
            conn.execute('INSERT INTO code_active VALUES (?,?,?) ON CONFLICT(module) DO UPDATE SET version=excluded.version, revision=excluded.revision',
                         (module, version, revision))
            conn.execute('INSERT INTO code_selections VALUES (?,?,?,?,?)',
                         (module, revision, version, control['version'] if control else None, datetime.now(timezone.utc).isoformat()))
            return {'module': module, 'version': version, 'revision': revision, 'digest': digest}


def model_client():
    import ai_config
    try:
        if os.environ.get('MIRU_ANDROID') == '1':
            from java import jclass
            from openai import OpenAI
            import httpx
            config = json.loads(str(jclass('com.miru.companion.PhoneCodingModel').connection()))
            client = OpenAI(base_url=config['host'], api_key=config['api_key'], timeout=120.0, max_retries=0,
                            http_client=httpx.Client(trust_env=False, follow_redirects=False, timeout=120.0))
        else:
            config = ai_config.get_tier_config('chat')
            if not config.get('model') or not ai_config._is_loopback(config.get('host', '')):
                raise CodingError('A local coding-capable model must be running.', 503)
            client = ai_config.get_tier_client('chat').with_options(timeout=120.0, max_retries=0)
        if not ai_config._is_loopback(str(client.base_url)):
            raise CodingError('Coding generation must stay on this device.', 503)
        return config, client
    except CodingError:
        raise
    except Exception:
        raise CodingError('The phone-local coding model is unavailable.', 503) from None


def generate_source(task, cases, previous_source='', feedback=None):
    try:
        config, client = model_client()
        response = client.chat.completions.create(model=config['model'], temperature=0, max_tokens=768,
            response_format={'type': 'json_object'}, messages=[
                {'role': 'system', 'content': 'You write executable JavaScript, not checklists. Return only JSON {"source":"function(input){...}"}. Implement the requested general algorithm. Input/output are JSON. No imports, files, network, app APIs or side effects. Return synchronously. When failures are supplied, replace the previous implementation with a real algorithm that changes with input; never copy a constant or the failing previous source. Check every supplied input/output mentally, including numeric strings and decimals. Never report tests passed; the host runs them.'},
                {'role': 'user', 'content': encode({'task': task, 'examples': cases[:2], 'previous_source': previous_source, 'failures': (feedback or [])[:2]})}])
        choice = response.choices[0]
        if choice.finish_reason != 'stop':
            raise CodingDraftError('The code was incomplete. Write a smaller complete function.', 422)
        try:
            candidate = json.loads(choice.message.content)
            if not isinstance(candidate, dict) or set(candidate) != {'source'} or not isinstance(candidate['source'], str) or not 1 <= len(candidate['source'].encode()) <= 16384:
                raise ValueError()
        except (ValueError, TypeError, RecursionError):
            raise CodingDraftError('Return only JSON with one source field containing a complete function.', 422) from None
        return candidate['source']
    except CodingError:
        raise
    except Exception:
        raise CodingError('The local model did not produce a complete coding candidate.', 503) from None


@contextmanager
def coding_session():
    if not _coding_job.acquire(timeout=3):
        raise CodingError('Another coding job is running; ordinary conversation remains available.', 409)
    try:
        yield
    finally:
        if os.environ.get('MIRU_ANDROID') == '1':
            try:
                from java import jclass
                jclass('com.miru.companion.PhoneCodingModel').stop()
            except Exception:
                pass
        _coding_job.release()


def learn(store, module, task, cases, *, activate=False, generator=None, runner=None, authority=None):
    with coding_session():
        return _learn(store, module, task, cases, activate=activate, generator=generator, runner=runner, authority=authority)


def draft_contract(text, previous=None):
    for retry in (False, True):
        try:
            return _draft_contract_once(text, previous, retry)
        except CodingDraftError:
            if retry:
                raise


def _draft_contract_once(text, previous=None, format_retry=False):
    if not isinstance(text, str) or not text.strip() or len(text) > 1200:
        raise CodingError('Describe the coding task within 1,200 characters.')
    config, client = model_client()
    try:
        response = client.chat.completions.create(model=config['model'], temperature=0, max_tokens=512,
            response_format={'type': 'json_object'}, messages=[
                {'role': 'system', 'content': 'Plan a real JavaScript coding task from the owner request. The code will receive JSON and return JSON, with no files, network or phone permissions. Prefer string input for text algorithms. Return only JSON {"supported":true,"module":"lowercase-slug","task":"precise algorithm","examples":[{"input":"example","output":1}]}. Include 2-4 clear examples from the request, or propose examples if the intended algorithm is unambiguous. Examples are proposed tests, not proof of owner approval. If the task is ambiguous or needs app-core/APK editing, external tools or permissions, return {"supported":false,"reason":"explain what is needed"}. Never substitute a checklist for code.'},
                {'role': 'user', 'content': encode({'request': text,
                    'format_retry': 'The previous plan had invalid fields. Follow the exact JSON contract.' if format_retry else None, 'existing': {
                    'module': previous['module'], 'task': previous['task'], 'examples': previous['cases'][:2]} if previous else None})}])
        choice = response.choices[0]
        if choice.finish_reason != 'stop':
            raise ValueError()
        spec = json.loads(choice.message.content)
        if not isinstance(spec, dict) or type(spec.get('supported')) is not bool:
            raise ValueError()
        if not spec['supported']:
            if set(spec) != {'supported', 'reason'} or not isinstance(spec['reason'], str) or not spec['reason'].strip() or not 1 <= len(spec['reason']) <= 240:
                raise ValueError()
            return spec
        if set(spec) != {'supported', 'module', 'task', 'examples'}:
            raise ValueError()
        if isinstance(spec['module'], str):
            spec['module'] = spec['module'].lower().replace('_', '-')
        identity(spec['module']);examples(spec['examples'])
        if not isinstance(spec['task'], str) or not 1 <= len(spec['task']) <= 1200:
            raise ValueError()
        # For an explicit reverse/backwards request, derive string expectations
        # in the host so a small local model cannot invent altered casing.
        if re.search(r'\b(?:reverse|backwards)\b', text, re.I):
            for case in spec['examples']:
                if isinstance(case['input'], str):
                    case['output'] = case['input'][::-1]
        return spec
    except (ValueError, TypeError, KeyError, RecursionError):
        raise CodingDraftError('The coding plan was incomplete; no code was activated.', 422) from None


def learn_request(store, text, *, activate=True, module=None, authority=None):
    with coding_session():
        if authority:
            authority()
        previous = store.read(module) if module else None
        spec = draft_contract(text, previous)
        if not spec['supported']:
            return {'ok': False, 'unsupported': True, 'reason': spec['reason'], 'active_changed': False}
        if authority:
            authority()
        result = _learn(store, module or spec['module'], spec['task'], spec['examples'],
                        activate=activate, authority=authority)
        return {**result, 'module': module or spec['module'], 'contract_origin': 'model_proposed_from_owner_request'}


def _learn(store, module, task, cases, *, activate=False, generator=None, runner=None, authority=None):
    identity(module)
    if not isinstance(task, str) or not task.strip() or len(task) > 1200 or type(activate) is not bool:
        raise CodingError('Describe the coding task within 1,200 characters and choose activation explicitly.')
    cases = examples(cases)
    state = store.state(module)
    previous = store.read(module)
    combined = list(previous['cases']) if previous else []
    for case in cases:
        if any(encode(case['input']) == encode(old['input']) and not same_json(case['output'], old['output']) for old in combined):
            raise CodingError('The new expected result conflicts with a saved regression. Review the behavior contract before replacing working code.', 409)
        if not any(encode(case) == encode(old) for old in combined):
            combined.append(case)
    examples(combined)
    source = previous['source'] if previous else ''
    feedback = []
    report = {'passed': False, 'case_count': len(combined), 'failures': []}
    generator = generator or generate_source
    for attempt in range(1, 4):
        try:
            source = generator(task, combined, source, feedback)
        except CodingDraftError as error:
            feedback = [{'reason': 'invalid_candidate', 'message': str(error)}]
            report = {'passed': False, 'case_count': len(combined), 'failures': feedback}
            if authority:
                authority()
            continue
        report = test_source(source, combined, runner)
        if authority:
            authority()
        if report['passed']:
            candidate = store.save_tested(module, task, source, combined, report, state['revision'])
            selection = store.select(module, candidate['version'], candidate['digest'], state['revision']) if activate else None
            old_lines = ((previous['source'] if previous else '') + '\n').splitlines(keepends=True)
            new_lines = (source + '\n').splitlines(keepends=True)
            diff = ''.join(difflib.unified_diff(old_lines, new_lines, fromfile=module+'/previous.js', tofile=module+'/candidate.js'))
            return {'ok': True, 'attempts': attempt, 'candidate': candidate, 'selection': selection,
                    'source_diff': diff, 'active_changed': activate}
        feedback = report['failures']
    return {'ok': False, 'attempts': 3, 'report': report, 'active_changed': False}
