from io import BytesIO
from uuid import uuid4

import pytest
from werkzeug.test import Client
from werkzeug.wrappers import Response

import auth
from scripts.serve_private_pairing import wifi_app
from test_shared_memory_backend import bearer, shared_backend, sign_in  # noqa: F401

PATH = '/api/phone-drafts/local'


@pytest.fixture
def setup(shared_backend):
    client = shared_backend.test_client()
    return client, bearer(auth.get_or_create_local_single_device_user())


def body():
    return {'request_id': str(uuid4()), 'kind': 'sms', 'number': '+12025550100', 'message': 'Tea\nচা'}


def test_phone_local_preview_confirm_one_time_release_and_no_sent_claim(setup):
    client, owner = setup
    payload = body()
    response = client.post(PATH, headers=owner, json=payload)
    assert response.status_code == 201 and response.cache_control.no_store
    row = response.json['request']
    assert response.json['communication_sent'] is False and row['state'] == 'draft'
    assert client.post(PATH, headers=owner, json=payload).status_code == 200
    url = PATH+'/'+row['id']
    confirm = {'revision': 1, 'digest': row['digest'], 'confirm': True}
    assert client.post(url+'/release', headers=owner, json=confirm).status_code == 409
    assert client.post(url+'/confirm', headers=owner, json={**confirm, 'confirm': 'true'}).status_code == 400
    assert client.post(url+'/confirm', headers=owner, json=confirm).json['request']['state'] == 'confirmed'
    receipt = client.post(url+'/release', headers=owner, json={**confirm, 'revision': 2}).json
    assert receipt['released'] is True and receipt['communication_sent'] is False
    assert receipt['descriptor']['message'] == payload['message']
    assert client.post(url+'/release', headers=owner, json={**confirm, 'revision': 2}).json['descriptor'] is None
    assert client.get('/api/chat/history', headers=owner).json == []


@pytest.mark.parametrize('request_args,status', [
    ({'json': []},400), ({'json': {'kind':'call'}},400),
    ({'data':'broken','content_type':'application/json'},400),
    ({'data':'x'*8193,'content_type':'application/json'},413),
    ({'data':'text','content_type':'text/plain'},415)])
def test_bad_api_bodies_do_not_create_requests(setup, request_args, status):
    client, owner = setup
    assert client.post(PATH, headers=owner, **request_args).status_code == status
    assert client.get(PATH, headers=owner).json['requests'] == []


def test_owner_only_across_guests_paired_tokens_query_tokens_and_private_listener(shared_backend, setup, monkeypatch):
    monkeypatch.setenv('SORA_LOCAL_PAIRING', '1')
    client, owner = setup
    guest = bearer(sign_in(client, auth.generate_invitation_codes(1)[0]))
    wifi = Client(wifi_app(shared_backend), Response)
    secure = {'base_url':'https://192.168.1.2', 'environ_overrides':{'REMOTE_ADDR':'192.168.1.3'}}
    code = client.post('/api/pairing/code', headers=owner).json['code']
    paired = bearer(wifi.post('/api/pairing/redeem', json={'code':code}, **secure).json)
    for headers in (guest, paired):
        assert client.post(PATH, headers=headers, json=body()).status_code in (401,403,404)
        assert client.get(PATH, headers=headers).status_code in (401,403,404)
        assert wifi.post(PATH, headers=headers, json=body(), **secure).status_code in (401,403,404)
    assert client.post(PATH, query_string={'token':owner['Authorization'][7:]}, json=body()).status_code == 403
    assert client.post(PATH, headers=owner, json=body(), environ_overrides={'REMOTE_ADDR':'192.168.1.3'}).status_code == 403
    assert client.get(PATH, headers=owner).json['requests'] == []


def test_local_chat_prepares_without_model_pairing_or_history(setup, monkeypatch):
    import core
    client, owner = setup
    def fail(*_, **__):
        raise AssertionError('Phone-local draft entered model path')
    monkeypatch.setattr(core, 'receive_chat_message', fail)
    identity = str(uuid4())
    command = f'/phone local sms {identity} +12025550100\nTea\nচা'
    response = client.post('/api/chat', headers=owner, json={'text':command})
    assert response.status_code == 200 and response.json['kind'] == 'local_phone_command'
    assert response.json['request']['state'] == 'draft'
    assert client.post('/api/chat', headers=owner, json={'text':command}).json['created'] is False
    assert len(client.post('/api/chat', headers=owner, json={'text':'/phone local list'}).json['requests']) == 1
    assert client.post('/api/chat', headers=owner, json={'text':f'/phone local read {identity}'}).json['request']['id'] == identity
    assert client.get('/api/chat/history', headers=owner).json == []
    assert client.post('/api/chat', headers=owner, data={'text':command,
                       'image':(BytesIO(b'test'),'test.png')}).status_code == 400


def test_registered_tool_prepares_only_with_verified_owner_context(shared_backend):
    from flask import g
    from tools import ToolRegistry
    tool = ToolRegistry.auto_discover().get('prepare_phone_action')
    args = {'kind':'call','number':'+12025550100','message':''}
    assert tool.execute(args)['status'] == 'error'
    account = auth.get_or_create_local_single_device_user()
    with shared_backend.app_context():
        g.user_id = account['user_id']
        g.user_data_dir = auth.get_user_data_dir(g.user_id)
        g.skill_owner_authorized = False
        assert tool.execute(args)['status'] == 'error'
        g.skill_owner_authorized = True
        result = tool.execute(args)
        assert result['status'] == 'ok' and result['request']['state'] == 'draft'
        assert result['communication_sent'] is False
        assert tool.execute({**args, 'confirm':True})['status'] == 'error'
