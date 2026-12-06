"""Authenticated local-owner API for real executable module learning and repair."""
import sqlite3
from flask import Blueprint, abort, jsonify
from werkzeug.exceptions import HTTPException
import code_engine
import skill_agent
import storage
from skill_proposals_api import _read_body

coding_bp = Blueprint('coding', __name__, url_prefix='/api/coding')


def owner():
    try:
        return skill_agent.owner_directory()
    except ValueError:
        abort(403, description='Coding requires the authenticated local owner on this device.')


@coding_bp.before_request
def guard():
    owner()


@coding_bp.after_request
def private(response):
    response.headers['Cache-Control'] = 'no-store'
    return response


@coding_bp.errorhandler(code_engine.CodingError)
def failure(error):
    return jsonify({'error': str(error)}), error.status


@coding_bp.errorhandler(sqlite3.Error)
def unavailable(error):
    return jsonify({'error': 'Coding storage unavailable; active code has not been replaced.'}), 503


def body(keys):
    value = _read_body(65536)
    if not isinstance(value, dict) or set(value) != set(keys):
        raise code_engine.CodingError('Use exactly the documented coding request fields.')
    return value


@coding_bp.post('/learn')
def learn():
    value = body({'module', 'task', 'examples', 'activate'})
    directory = owner()
    def recheck():
        if owner() != directory:
            abort(403, description='The coding account changed during generation.')
    return jsonify(code_engine.learn(code_engine.CodeStore(directory), value['module'], value['task'],
                                    value['examples'], activate=value['activate'], authority=recheck))


@coding_bp.get('')
def modules():
    return jsonify(code_engine.CodeStore(owner()).list_active())


@coding_bp.get('/<module>')
def active(module):
    store = code_engine.CodeStore(owner())
    return jsonify({'active': store.read(module), 'control': store.state(module)})


@coding_bp.post('/jobs')
def start_job():
    import coding_jobs
    value = body({'request', 'activate'})
    return jsonify(coding_jobs.submit(value['request'], activate=value['activate'])), 202


@coding_bp.get('/jobs/latest')
def latest_job():
    import coding_jobs
    value = coding_jobs.read(owner())
    return jsonify({'job': value, 'reply': coding_jobs.progress(value)})


@coding_bp.get('/jobs/<uuid:job_id>')
def read_job(job_id):
    import coding_jobs
    value = coding_jobs.read(owner(), str(job_id))
    if value is None:
        raise code_engine.CodingError('Coding job not found.', 404)
    return jsonify({'job': value, 'reply': coding_jobs.progress(value)})


@coding_bp.post('/<module>/run')
def run(module):
    value = body({'input'})
    row = code_engine.CodeStore(owner()).read(module)
    if row is None:
        raise code_engine.CodingError('No tested coding version is active.', 409)
    return jsonify({'module': module, 'version': row['version'], 'digest': row['digest'],
                    'output': code_engine.run_source(row['source'], value['input'])})


@coding_bp.get('/<module>/versions/<int:version>')
def version(module, version):
    return jsonify(code_engine.CodeStore(owner()).read(module, version))


@coding_bp.post('/<module>/select')
def select(module):
    value = body({'version', 'digest', 'revision', 'confirm'})
    if (value['confirm'] is not True or type(value['version']) is not int or value['version'] < 1
            or type(value['revision']) is not int or value['revision'] < 0):
        raise code_engine.CodingError('Select an exact tested version and current revision explicitly.')
    store = code_engine.CodeStore(owner())
    row = store.read(module, value['version'])
    if row['digest'] != value['digest']:
        raise code_engine.CodingError('Source digest changed; reload the exact version.', 409)
    report = code_engine.test_source(row['source'], row['cases'])
    if not report['passed']:
        return jsonify({'ok': False, 'report': report, 'active_changed': False}), 409
    return jsonify(store.select(module, value['version'], value['digest'], value['revision']))
