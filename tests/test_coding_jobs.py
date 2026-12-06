from types import SimpleNamespace
import threading
import pytest
import auth
import code_engine
import coding_jobs
from spoken_tasks import handler_for
from test_voice_task_commands import phone, voice, saved_reply  # noqa: F401
from test_shared_memory_backend import bearer, shared_backend  # noqa: F401


@pytest.fixture
def queued(monkeypatch):
    calls = []
    monkeypatch.setattr(coding_jobs, '_slots', threading.BoundedSemaphore(2))
    monkeypatch.setattr(coding_jobs, '_pool', SimpleNamespace(submit=lambda function: calls.append(function)))
    monkeypatch.setattr(code_engine, 'draft_contract', lambda text, previous=None: {
        'supported': True, 'module': 'uppercase', 'task': 'Uppercase text',
        'examples': [{'input': 'hello', 'output': 'HELLO'}, {'input': '', 'output': ''}]})
    monkeypatch.setattr(code_engine, 'generate_source', lambda *args: 'upper')
    monkeypatch.setattr(code_engine, 'run_source', lambda source, value: value.upper() if source == 'upper' else 'wrong')
    return calls


def test_spoken_job_ack_is_immediate_deduplicated_then_real_store_result_is_usable(phone, queued):
    client, headers = phone
    ack, _ = saved_reply(client, headers, voice(client, headers, 'Learn a coding skill to uppercase text'))
    assert ack['kind'] == 'coding_command' and ack['state'] == 'queued' and len(queued) == 1
    repeat, _ = saved_reply(client, headers, voice(client, headers, 'Learn a coding skill to uppercase text'))
    assert repeat['job_id'] == ack['job_id'] and repeat['deduplicated'] and len(queued) == 1
    waiting, _ = saved_reply(client, headers, voice(client, headers, 'How is my coding task?'))
    assert waiting['state'] == 'queued' and 'still writing' in waiting['reply']
    queued.pop(0)()
    result = client.get('/api/coding/jobs/' + ack['job_id'], headers=headers).json
    assert result['job']['state'] == 'completed'
    assert result['job']['result']['contract_origin'] == 'model_proposed_from_owner_request'
    spoken, _ = saved_reply(client, headers, voice(client, headers, 'Use my latest coding skill on a new sentence'))
    assert spoken['output'] == 'A NEW SENTENCE'
    library, _ = saved_reply(client, headers, voice(client, headers, 'Show my coding skills'))
    assert library['modules'][0]['module'] == 'uppercase'
    assert client.get('/api/notes', headers=headers).json['notes'] == []


def test_failed_improvement_keeps_working_code_usable(phone, queued, monkeypatch):
    client, headers = phone
    saved_reply(client, headers, voice(client, headers, 'Learn a coding skill to uppercase text'))
    queued.pop(0)()
    monkeypatch.setattr(code_engine, 'generate_source', lambda *args: 'broken')
    ack, _ = saved_reply(client, headers, voice(client, headers, 'Improve my latest coding skill: keep every letter'))
    queued.pop(0)()
    result = client.get('/api/coding/jobs/' + ack['job_id'], headers=headers).json
    assert result['job']['state'] == 'failed' and not result['job']['result']['active_changed']
    spoken, _ = saved_reply(client, headers, voice(client, headers, 'Use my latest coding skill on still working'))
    assert spoken['output'] == 'STILL WORKING' and spoken['version'] == 1


def test_queue_capacity_and_interrupted_epoch_never_auto_replay(phone, queued, monkeypatch):
    client, headers = phone
    body = {'request': 'First task', 'activate': True}
    first = client.post('/api/coding/jobs', headers=headers, json=body)
    assert first.status_code == 202 and first.cache_control.no_store
    assert client.post('/api/coding/jobs', headers=headers, json={**body, 'request': 'Second task'}).status_code == 202
    assert client.post('/api/coding/jobs', headers=headers, json={**body, 'request': 'Third task'}).status_code == 429
    monkeypatch.setattr(coding_jobs, '_epoch', 'different-process')
    status = client.get('/api/coding/jobs/' + first.json['job_id'], headers=headers).json
    assert status['job']['state'] == 'interrupted' and 'not automatically restarted' in status['reply']
    assert len(queued) == 2


def test_lost_owner_authority_prevents_queued_code_activation(phone, queued, monkeypatch):
    client, headers = phone
    submitted = client.post('/api/coding/jobs', headers=headers, json={'request': 'Uppercase', 'activate': True})
    lookup = auth.get_user_by_token
    monkeypatch.setattr(auth, 'get_user_by_token', lambda *a: (None, None))
    queued.pop(0)()
    monkeypatch.setattr(auth, 'get_user_by_token', lookup)
    status = client.get('/api/coding/jobs/' + submitted.json['job_id'], headers=headers).json
    assert status['job']['state'] == 'failed' and not status['job']['result']['active_changed']
    assert client.get('/api/coding/uppercase', headers=headers).json['active'] is None


def test_other_account_remote_and_quoted_notes_do_not_start_coding(phone, queued):
    client, headers = phone
    body = {'request': 'Uppercase', 'activate': True}
    other = bearer(auth.login_with_code(auth.generate_invitation_codes(1)[0]))
    assert client.post('/api/coding/jobs', headers=other, json=body).status_code == 403
    assert client.post('/api/coding/jobs', headers=headers, environ_overrides={'REMOTE_ADDR': '192.0.2.2'}, json=body).status_code == 403
    assert client.post('/api/coding/jobs', json=body).status_code in (401, 403)
    assert handler_for("Don't learn a coding skill to uppercase text") is None
    note, _ = saved_reply(client, headers, voice(client, headers, 'Save a note titled Idea saying Learn a coding skill to uppercase text'))
    assert note['kind'] == 'note_command' and queued == []


def test_typed_natural_request_uses_same_background_coding_job(phone, queued):
    client, headers = phone
    result = client.post('/api/chat', headers=headers, json={'text': 'Learn a coding skill to uppercase text'})
    assert result.status_code == 200 and result.json['kind'] == 'coding_command'
    assert result.json['state'] == 'queued' and len(queued) == 1
    queued.pop(0)()
    assert client.get('/api/coding/jobs/latest', headers=headers).json['job']['state'] == 'completed'


def test_voice_rollback_restores_previous_active_not_unselected_candidate(phone, queued, monkeypatch):
    client, headers = phone
    saved_reply(client, headers, voice(client, headers, 'Learn a coding skill to uppercase text'))
    queued.pop(0)()
    pending = client.post('/api/coding/learn', headers=headers, json={'module': 'uppercase', 'task': 'Pending variant',
        'examples': [{'input': 'test', 'output': 'TEST'}], 'activate': False}).json
    assert pending['candidate']['version'] == 2
    updated = client.post('/api/coding/learn', headers=headers, json={'module': 'uppercase', 'task': 'Active variant',
        'examples': [{'input': 'more', 'output': 'MORE'}], 'activate': True}).json
    assert updated['selection']['version'] == 3
    result, _ = saved_reply(client, headers, voice(client, headers, 'Roll back my latest coding skill'))
    assert result['selection']['version'] == 1
    assert client.get('/api/coding/uppercase', headers=headers).json['active']['version'] == 1
    assert client.get('/api/coding/uppercase/versions/2', headers=headers).status_code == 200
