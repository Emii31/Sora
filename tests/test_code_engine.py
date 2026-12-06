import json
from unittest.mock import Mock
import pytest
import code_engine as coding
import auth
from test_voice_task_commands import phone  # noqa: F401
from test_shared_memory_backend import bearer, shared_backend  # noqa: F401

CASES = [{'input': [2, 3], 'output': 5}, {'input': [9, -4], 'output': 5}]


def runner(source, value):
    if source == 'broken':
        return 0
    if source == 'sum':
        return sum(value)
    raise coding.CodingError('Generated function failed.')


def test_repairs_failed_code_then_saves_and_activates_only_tested_version(tmp_path):
    store = coding.CodeStore(tmp_path)
    generate = Mock(side_effect=['broken', 'sum'])
    result = coding.learn(store, 'sum-numbers', 'Sum every input number', CASES,
                          activate=True, generator=generate, runner=runner)
    assert result['ok'] and result['attempts'] == 2 and result['selection']['revision'] == 1
    assert generate.call_args_list[1].args[3][0]['reason'] == 'wrong_output'
    assert store.read('sum-numbers')['source'] == 'sum'
    assert store.path.stat().st_mode & 0o777 == 0o600
    with store.db() as conn:
        assert conn.execute('SELECT COUNT(*) FROM code_versions').fetchone()[0] == 1


def test_failed_improvement_keeps_active_code_and_all_previous_tests(tmp_path):
    store = coding.CodeStore(tmp_path)
    coding.learn(store, 'sum', 'sum', CASES, activate=True, generator=lambda *a: 'sum', runner=runner)
    before = store.read('sum')
    generate = Mock(return_value='broken')
    result = coding.learn(store, 'sum', 'Improve sum', [{'input': [], 'output': 0}],
                          activate=True, generator=generate, runner=runner)
    assert not result['ok'] and not result['active_changed'] and generate.call_count == 3
    assert generate.call_args.args[1] == CASES + [{'input': [], 'output': 0}]
    assert store.read('sum') == before


def test_immutable_versions_explicit_selection_and_rollback_survive_restart(tmp_path):
    store = coding.CodeStore(tmp_path)
    first = coding.learn(store, 'sum', 'sum', CASES, activate=True, generator=lambda *a: 'sum', runner=runner)
    second = coding.learn(store, 'sum', 'faster sum', CASES, generator=lambda *a: 'sum', runner=runner)
    assert second['candidate']['version'] == 2 and not second['active_changed']
    assert store.read('sum')['version'] == 1
    selected = store.select('sum', 2, second['candidate']['digest'], 1)
    restarted = coding.CodeStore(tmp_path)
    assert restarted.read('sum')['version'] == 2
    restarted.select('sum', 1, first['candidate']['digest'], selected['revision'])
    assert restarted.read('sum')['version'] == 1
    assert restarted.read('sum', 2)['source'] == 'sum'
    with pytest.raises(coding.CodingError) as stale:
        restarted.select('sum', 2, second['candidate']['digest'], 1)
    assert stale.value.status == 409
    with pytest.raises(coding.CodingError):
        restarted.select('sum', 2, '0' * 64, 3)


def test_owner_context_or_concurrent_selection_change_never_activates(tmp_path):
    store = coding.CodeStore(tmp_path)
    denied = Mock(side_effect=coding.CodingError('Session changed', 403))
    with pytest.raises(coding.CodingError):
        coding.learn(store, 'sum', 'sum', CASES, activate=True, generator=lambda *a: 'sum', runner=runner, authority=denied)
    assert store.read('sum') is None
    first = coding.learn(store, 'sum', 'sum', CASES, activate=True, generator=lambda *a: 'sum', runner=runner)
    def changed(*args):
        store.select('sum', 1, first['candidate']['digest'], 1)
        return 'sum'
    with pytest.raises(coding.CodingError) as conflict:
        coding.learn(store, 'sum', 'new task', CASES, activate=True, generator=changed, runner=runner)
    assert conflict.value.status == 409 and store.read('sum')['version'] == 1


@pytest.mark.parametrize('a,b,equal', [(True, 1, False), (False, 0, False), (1, 1.0, True),
    ({'x': [False]}, {'x': [0]}, False), (None, None, True)])
def test_host_compares_real_json_types_not_model_pass_claims(a, b, equal):
    assert coding.same_json(a, b) is equal


def test_empty_unbounded_or_executable_expectations_refused(tmp_path):
    generate = Mock()
    for cases in [[], [{'input': 1, 'output': float('nan')}], [{'input': 1, 'output': 2, 'test_code': 'pass'}],
                  [{'input': 'x' * 3000, 'output': 1}]]:
        with pytest.raises(coding.CodingError):
            coding.learn(coding.CodeStore(tmp_path), 'bad', 'task', cases, generator=generate)
    generate.assert_not_called()
    with pytest.raises(coding.CodingError):
        coding.run_source('', {})


def test_real_owner_api_flow_and_other_account_remote_refusal(phone, monkeypatch):
    client, headers = phone
    monkeypatch.setattr(coding, 'generate_source', lambda *args: 'sum')
    monkeypatch.setattr(coding, 'run_source', runner)
    spec = {'module': 'sum', 'task': 'sum', 'examples': CASES, 'activate': True}
    learned = client.post('/api/coding/learn', headers=headers, json=spec)
    assert learned.status_code == 200 and learned.json['ok'] and learned.cache_control.no_store
    assert client.post('/api/coding/sum/run', headers=headers, json={'input': [17, -2]}).json['output'] == 15
    other = bearer(auth.login_with_code(auth.generate_invitation_codes(1)[0]))
    assert client.post('/api/coding/learn', headers=other, json=spec).status_code == 403
    assert client.post('/api/coding/learn', headers=headers, environ_overrides={'REMOTE_ADDR': '192.0.2.4'}, json=spec).status_code == 403
    assert client.post('/api/coding/learn', json=spec).status_code in (401, 403)
    assert client.post('/api/coding/learn', headers=headers, json={**spec, 'exec': 'anything'}).status_code == 400
    assert client.get('/api/notes', headers=headers).json['notes'] == []


def test_production_executor_fails_closed_without_android(tmp_path):
    with pytest.raises(coding.CodingError) as blocked:
        coding.run_source('function(x){return x}', {'x': 3})
    assert blocked.value.status == 503


def test_conflicting_contract_does_not_spend_inference_or_replace_code(tmp_path):
    store = coding.CodeStore(tmp_path)
    coding.learn(store, 'sum', 'sum', CASES, activate=True, generator=lambda *a: 'sum', runner=runner)
    generate = Mock()
    with pytest.raises(coding.CodingError) as error:
        coding.learn(store, 'sum', 'different result', [{'input': [2, 3], 'output': 6}], generator=generate, runner=runner)
    assert error.value.status == 409
    generate.assert_not_called()
    assert store.read('sum')['source'] == 'sum'


def test_malformed_generation_is_repaired_without_asking_owner(tmp_path):
    generate = Mock(side_effect=[coding.CodingDraftError('Incomplete code', 422), 'sum'])
    result = coding.learn(coding.CodeStore(tmp_path), 'sum', 'sum', CASES,
                          generator=generate, runner=runner, activate=True)
    assert result['ok'] and result['attempts'] == 2
    assert generate.call_args.args[3][0]['reason'] == 'invalid_candidate'


def test_malformed_contract_is_retried_with_format_feedback(monkeypatch):
    spec = {'supported': True, 'module': 'sum', 'task': 'sum', 'examples': CASES}
    once = Mock(side_effect=[coding.CodingDraftError('Bad plan', 422), spec])
    monkeypatch.setattr(coding, '_draft_contract_once', once)
    assert coding.draft_contract('Learn sum') == spec
    assert once.call_args.args[2] is True


def test_coding_tools_are_discoverable_and_refuse_missing_owner_context():
    from tools import ToolRegistry
    registry = ToolRegistry.auto_discover()
    for name in ('learn_code', 'run_learned_code', 'inspect_learned_code', 'select_learned_code'):
        assert registry.get(name) is not None
    json.dumps(registry.to_tools())
    result = registry.get('learn_code').execute({'module': 'sum', 'task': 'sum', 'examples': CASES, 'activate': True})
    assert result['ok'] is False and result['active_changed'] is False
