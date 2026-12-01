import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import ai_config
import auth
import skill_draft
import skill_proposals
from test_shared_memory_backend import bearer, shared_backend  # noqa: F401

PROPOSAL = {'schema_version': 1, 'skill_id': 'packing-note', 'name': 'Packing',
            'description': 'Save a supplied packing list', 'capability': 'notes.checklist',
            'settings': {'title': 'Packing'}}


@pytest.fixture
def owner(shared_backend):
    return shared_backend.test_client(), bearer(auth.get_or_create_local_single_device_user())


def draft(client, headers, command='/skill draft notes.checklist\nSave a packing checklist'):
    return client.post('/api/chat', headers=headers, json={'text': command})


def test_draft_uses_existing_owner_chat_and_remains_pending(owner, monkeypatch):
    client, headers = owner
    monkeypatch.setattr(skill_draft, 'generate_candidate', lambda *_: (PROPOSAL, None))
    response = draft(client, headers)
    assert response.status_code == 200 and response.cache_control.no_store
    assert response.json['proposal']['status'] == 'pending'
    assert response.json['execution_performed'] is False and response.json['approval_changed'] is False
    assert draft(client, headers).json['created'] is False
    assert client.get('/api/notes', headers=headers).json['notes'] == []
    assert client.get('/api/chat/history', headers=headers).json == []
    proposal = response.json['proposal']
    assert client.post('/api/skill-proposals/packing-note/1/approve', headers=headers,
                       json={'digest': proposal['digest'], 'confirm': True}).status_code == 200
    assert client.put('/api/skill-proposals/packing-note/control', headers=headers,
                      json={'mode': 'disabled', 'revision': 0, 'confirm': True}).status_code == 200
    repeated = draft(client, headers).json
    assert repeated['created'] is False and repeated['proposal']['status'] == 'approved'
    assert client.get('/api/skill-proposals/packing-note/control', headers=headers).json['mode'] == 'disabled'


@pytest.mark.parametrize('raw', ['not json', '[]', '{"supported":1}',
    json.dumps({'supported': True, 'proposal': {**PROPOSAL, 'confirm': True}}),
    json.dumps({'supported': False, 'reason': 'Unsupported', 'proposal': PROPOSAL}),
    json.dumps({'supported': True, 'proposal': {**PROPOSAL, 'capability': 'shell'}})])
def test_model_output_is_untrusted_and_cannot_invent_approval_or_capability(raw):
    with pytest.raises(skill_draft.DraftInvalid):
        skill_draft.parse_candidate(raw, 'notes.checklist')


def test_parse_accepts_exact_supported_config_and_rejects_capability_switch():
    raw = json.dumps({'supported': True, 'proposal': PROPOSAL})
    assert skill_draft.parse_candidate(raw, 'notes.checklist')[0]['settings']['title'] == 'Packing'
    with pytest.raises(skill_draft.DraftInvalid):
        skill_draft.parse_candidate(raw, 'text.checklist')


@pytest.mark.parametrize('command', ['/skill draft', '/skill draft shell\nRun code',
    '/skill draft notes.checklist', '/skill draft notes.checklist\n',
    '/skill draft notes.checklist\n' + 'x' * 601,
    '/skill draft notes.checklist\n' + '\U0001f600' * 400])
def test_invalid_requests_make_no_model_call(owner, monkeypatch, command):
    client, headers = owner
    called = Mock(side_effect=AssertionError('Unexpected model call'))
    monkeypatch.setattr(skill_draft, 'generate_candidate', called)
    assert draft(client, headers, command).status_code == 400
    called.assert_not_called()


def test_unsupported_request_and_model_failure_have_no_persisted_proposal(owner, monkeypatch):
    client, headers = owner
    monkeypatch.setattr(skill_draft, 'generate_candidate', lambda *_: (None, 'Not a supported checklist action.'))
    assert draft(client, headers).json['supported'] is False
    def fail(*_):
        raise skill_draft.DraftUnavailable('Model unavailable; nothing saved.')
    monkeypatch.setattr(skill_draft, 'generate_candidate', fail)
    assert draft(client, headers).status_code == 503
    assert client.get('/api/skill-proposals', headers=headers).json['proposals'] == []


def test_query_only_guest_and_attachment_requests_never_draft(owner, monkeypatch):
    from io import BytesIO
    client, headers = owner
    called = Mock(side_effect=AssertionError('Unexpected model call'))
    monkeypatch.setattr(skill_draft, 'generate_candidate', called)
    assert client.post('/api/chat', query_string={'token': headers['Authorization'][7:]},
                       json={'text': '/skill draft notes.checklist\nPacking'}).status_code == 403
    code = auth.generate_invitation_codes(1)[0]
    guest = client.post('/api/auth/login', json={'code': code}).json
    assert draft(client, bearer(guest)).status_code == 403
    assert client.post('/api/chat', headers=headers,
                       data={'text': '/skill draft notes.checklist\nPacking',
                             'image': (BytesIO(b'test'), 'test.png')}).status_code == 400
    called.assert_not_called()


def test_model_request_is_compact_local_only_and_has_no_tools(monkeypatch):
    completion = Mock(return_value=SimpleNamespace(choices=[SimpleNamespace(
        finish_reason='stop', message=SimpleNamespace(content=json.dumps({'supported': True, 'proposal': PROPOSAL})))]))
    client = Mock()
    client.with_options.return_value.base_url = 'http://127.0.0.1:11434/v1/'
    client.with_options.return_value.chat.completions.create = completion
    monkeypatch.setattr(ai_config, 'get_tier_config', lambda *_: {'host': 'http://127.0.0.1:11434/v1', 'model': 'local'})
    monkeypatch.setattr(ai_config, 'get_tier_client', lambda *_: client)
    assert skill_draft.generate_candidate('notes.checklist', 'Packing')[0]['skill_id'] == 'packing-note'
    kwargs = completion.call_args.kwargs
    assert kwargs['max_tokens'] == 256 and kwargs['temperature'] == 0 and 'tools' not in kwargs
    assert len(kwargs['messages']) == 2
    assert kwargs['response_format']['type'] == 'json_schema'
    schema = kwargs['response_format']['json_schema']['schema']
    fields = schema['anyOf'][0]['properties']['proposal']['properties']
    assert fields['capability']['enum'] == ['notes.checklist']
    assert fields['settings']['additionalProperties'] is False
    text_fields = skill_draft.response_schema('text.checklist')['anyOf'][0]['properties']['proposal']['properties']
    assert 'title' not in text_fields['settings']['properties']
    client.with_options.assert_called_once_with(timeout=45.0, max_retries=0)
    monkeypatch.setattr(ai_config, 'get_tier_config', lambda *_: {'host': 'https://example.com/v1', 'model': 'remote'})
    with pytest.raises(skill_draft.DraftUnavailable):
        skill_draft.generate_candidate('notes.checklist', 'Packing')
    assert completion.call_count == 1


def test_truncated_model_completion_and_secret_exception_fail_closed(monkeypatch):
    client = Mock()
    client.with_options.return_value.base_url = 'http://127.0.0.1:11434/v1/'
    completion = client.with_options.return_value.chat.completions.create
    monkeypatch.setattr(ai_config, 'get_tier_config', lambda *_: {'host': 'localhost:11434', 'model': 'local'})
    monkeypatch.setattr(ai_config, 'get_tier_client', lambda *_: client)
    completion.return_value = SimpleNamespace(choices=[SimpleNamespace(finish_reason='length')])
    with pytest.raises(skill_draft.DraftInvalid):
        skill_draft.generate_candidate('notes.checklist', 'Packing')
    completion.side_effect = RuntimeError('private credential must not appear')
    with pytest.raises(skill_draft.DraftUnavailable) as error:
        skill_draft.generate_candidate('notes.checklist', 'Packing')
    assert 'credential' not in str(error.value)


def test_config_client_endpoint_race_cannot_send_request_to_remote(monkeypatch):
    client = Mock()
    client.with_options.return_value.base_url = 'https://example.com/v1/'
    monkeypatch.setattr(ai_config, 'get_tier_config', lambda *_: {'host': 'localhost:11434', 'model': 'local'})
    monkeypatch.setattr(ai_config, 'get_tier_client', lambda *_: client)
    with pytest.raises(skill_draft.DraftUnavailable):
        skill_draft.generate_candidate('notes.checklist', 'Private checklist request')
    client.with_options.return_value.chat.completions.create.assert_not_called()


def test_owner_authority_is_rechecked_after_inference(owner, monkeypatch):
    import skill_agent
    client, headers = owner
    real_owner_directory = skill_agent.owner_directory
    calls = []
    def authority():
        calls.append(True)
        if len(calls) == 2:
            raise ValueError('Owner authority no longer available.')
        return real_owner_directory()
    monkeypatch.setattr(skill_agent, 'owner_directory', authority)
    monkeypatch.setattr(skill_draft, 'generate_candidate', lambda *_: (PROPOSAL, None))
    assert draft(client, headers).status_code == 400
    assert len(calls) == 2
    assert client.get('/api/skill-proposals', headers=headers).json['proposals'] == []
