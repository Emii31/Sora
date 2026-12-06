"""Trusted synthetic qualifier, never generated code and never a production entrypoint."""
import json
import urllib.request
import time


def call(base, path, token=None, body=None):
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['Authorization'] = 'Bearer ' + token
    request = urllib.request.Request(base + path, data=json.dumps(body).encode() if body is not None else None, headers=headers)
    with urllib.request.urlopen(request, timeout=600) as response:
        return json.load(response)


def qualify(base, token):
    import app, auth, code_engine, code_engine_api, storage
    cases = [{'input': [2, 3], 'output': 5}, {'input': [], 'output': 0}, {'input': [-7, 3], 'output': -4}]
    spec = {'module': 'sum-values', 'task': 'Return the numeric sum of all numbers in the input array. Empty array returns 0.',
            'examples': cases, 'activate': True}
    first = call(base, '/api/coding/learn', token, spec)
    assert first['ok'] and first['selection']['version'] == 1
    assert call(base, '/api/coding/sum-values/run', token, {'input': [17, -2, 99]})['output'] == 114
    digest = first['candidate']['digest']
    # Inject a known faulty candidate to exercise REAL model-driven repair after failure.
    generated = code_engine.generate_source
    attempts = []
    def fault_then_model(task, examples, previous, feedback):
        attempts.append(bool(feedback))
        if len(attempts) == 1:
            return 'function(input){return 0;}'
        return generated(task, examples, previous, feedback)
    more = [{'input': ['3', '4'], 'output': 7}, {'input': ['1.25', '2.75'], 'output': 4}]
    identity, user = auth.get_user_by_token(token)
    with app.app.test_request_context('/api/coding/learn', method='POST', base_url='http://127.0.0.1', headers={'Authorization': 'Bearer ' + token}, environ_base={'REMOTE_ADDR': '127.0.0.1'}):
        from flask import g
        g.user_id, g.user_data_dir, g.skill_owner_authorized = identity, storage.get_data_dir(), True
        assert app.app.preprocess_request() is None
        store = code_engine.CodeStore(storage.get_data_dir())
        repaired = code_engine.learn(store, 'sum-values',
            'Sum array values as numbers, including numeric strings and decimals. Empty returns 0.', more,
            activate=True, generator=fault_then_model, authority=code_engine_api.owner)
        assert repaired['ok'], repr(repaired)
        assert repaired['attempts'] >= 2 and len(repaired['candidate']['cases']) == 5
        before = store.read('sum-values')
        rejected = code_engine.learn(store, 'sum-values', 'Keep sum correct', cases,
            activate=True, generator=lambda *args: 'function(input){return -999;}', authority=code_engine_api.owner)
        assert not rejected['ok'] and rejected['attempts'] == 3 and store.read('sum-values') == before
    upgraded = call(base, '/api/coding/sum-values', token)
    assert upgraded['active']['version'] == 2
    assert call(base, '/api/coding/sum-values/run', token, {'input': ['12.5', '-2.25']})['output'] == 10.25
    call(base, '/api/coding/sum-values/select', token,
         {'version': 1, 'digest': digest, 'revision': upgraded['control']['revision'], 'confirm': True})
    assert call(base, '/api/coding/sum-values/run', token, {'input': [20, 22]})['output'] == 42
    assert call(base, '/api/coding/sum-values/versions/2', token)['source'] == repaired['candidate']['source']
    rolled = call(base, '/api/chat', token, {'text': 'Roll back my latest coding skill', 'turn_complete': True, 'voice_reply': True})
    assert rolled['voice_task'] and rolled['selection']['version'] == 2
    call(base, '/api/coding/sum-values/select', token,
         {'version': 1, 'digest': digest, 'revision': rolled['selection']['revision'], 'confirm': True})
    request = 'Learn a coding skill that returns the input text string backwards, character by character, preserving every character exactly.'
    ack = call(base, '/api/chat', token, {'text': request, 'turn_complete': True, 'voice_reply': True})
    assert ack.get('voice_task') and ack.get('kind') == 'coding_command' and ack.get('state') == 'queued', repr(ack)
    repeated = call(base, '/api/chat', token, {'text': request, 'turn_complete': True, 'voice_reply': True})
    assert repeated['job_id'] == ack['job_id'] and repeated['deduplicated']
    history = call(base, '/api/chat/history', token)
    matches = [row for row in history if row['id'] == ack['msg_id'] + '_reply']
    assert len(matches) == 1 and matches[0]['text'] == ack['reply']
    end = time.monotonic() + 360
    while time.monotonic() < end:
        job = call(base, '/api/coding/jobs/' + ack['job_id'], token)['job']
        if job['state'] not in ('queued', 'running'):
            break
        time.sleep(.25)
    assert job['state'] == 'completed', job.get('result')
    assert job['result']['contract_origin'] == 'model_proposed_from_owner_request'
    use = call(base, '/api/chat', token, {'text': 'Use my latest coding skill on Abc 123', 'turn_complete': True, 'voice_reply': True})
    assert use['voice_task'] and use['output'] == '321 cbA'
    return json.dumps({'real_local_model_generated_source': first['candidate']['source'],
        'real_local_model_repaired_source': repaired['candidate']['source'], 'active_digest': digest,
        'natural_request_generated_source': job['result']['candidate']['source'],
        'real_model_generation_passed': True, 'independent_holdout_input_passed': True,
        'deliberately_faulty_candidate_injected': True, 'model_repaired_after_host_test_failure': True,
        'previous_regressions_retained': True, 'failed_improvement_kept_working_version': True,
        'tested_rollback_passed': True, 'old_and_new_source_retained': True,
        'natural_coding_job_ack_persisted': True, 'pending_coding_request_deduplicated': True,
        'real_model_planned_and_wrote_natural_request': True, 'learned_text_skill_executed': True,
        'voice_rollback_restored_previous_active': True})


def restarted(base, token, expected):
    active = call(base, '/api/coding/sum-values', token)
    assert active['active']['version'] == 1 and active['active']['digest'] == expected
    assert call(base, '/api/coding/sum-values/run', token, {'input': [100, -13]})['output'] == 87
    assert call(base, '/api/coding/jobs/latest', token)['job']['state'] == 'completed'
    assert call(base, '/api/chat', token, {'text': 'Use my latest coding skill on KeepGoing',
        'turn_complete': True, 'voice_reply': True})['output'] == 'gnioGpeeK'
    return True
