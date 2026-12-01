from uuid import uuid4
import json
import pytest
from werkzeug.test import Client
from werkzeug.wrappers import Response

import auth
from scripts.serve_private_pairing import wifi_app
from test_shared_memory_backend import bearer, shared_backend, sign_in  # noqa: F401

PATH='/api/local-contacts'
PHONE='/api/phone-drafts/local'
NUMBER='+12025550100'


@pytest.fixture
def setup(shared_backend):
    return shared_backend.test_client(),bearer(auth.get_or_create_local_single_device_user())


def fields(**changes):
    return {'request_id':str(uuid4()),'display_name':'Amma','number':NUMBER,'aliases':['Mom','মা'],'confirm':True,**changes}


def test_owner_opt_in_lookup_edit_delete_and_no_communication(setup):
    client,owner=setup
    assert client.post(PATH,headers=owner,json=fields(confirm=False)).status_code==400
    assert client.get(PATH,headers=owner).json['contacts']==[]
    payload=fields();result=client.post(PATH,headers=owner,json=payload)
    assert result.status_code==201 and result.cache_control.no_store
    row=result.json['contact'];url=PATH+'/'+row['id']
    lookup=client.post(PATH+'/lookup',headers=owner,json={'query':'mom'})
    assert lookup.status_code==200 and lookup.cache_control.no_store
    assert lookup.json['resolution']=='single' and NUMBER not in json.dumps(lookup.json)
    request={'request_id':str(uuid4()),'kind':'sms','message':'Tea','contact_id':row['id'],
             'contact_revision':1,'confirm_selection':True}
    assert client.post(PHONE+'/from-contact',headers=owner,json={**request,'confirm_selection':False}).status_code==400
    draft=client.post(PHONE+'/from-contact',headers=owner,json=request)
    assert draft.status_code==201 and draft.json['communication_sent'] is False
    assert draft.json['request']['state']=='draft' and draft.json['request']['recipient_label']=='Amma'
    assert draft.json['request']['number']==NUMBER
    update={'revision':1,'display_name':'Updated','number':'+12025550101','aliases':['Mom'],'confirm':True}
    assert client.put(url,headers=owner,json=update).json['contact']['revision']==2
    assert client.put(url,headers=owner,json=update).status_code==409
    assert client.post(PATH,headers=owner,json=payload).json['contact']['number']=='+12025550101'
    assert client.post(PHONE+'/from-contact',headers=owner,json={**request,'request_id':str(uuid4())}).status_code==409
    assert client.delete(url,headers=owner,json={'revision':2,'confirm':True}).json['contact']['deleted']
    assert client.post(PATH+'/lookup',headers=owner,json={'query':'Mom'}).json['resolution']=='none'
    assert client.post(PATH,headers=owner,json=payload).json['contact']['deleted']
    assert client.get('/api/chat/history',headers=owner).json==[]


@pytest.mark.parametrize('request_args,status',[
    ({'json':[]},400),({'json':{}},400),({'data':'bad','content_type':'application/json'},400),
    ({'data':'x'*8193,'content_type':'application/json'},413),
    ({'data':'text','content_type':'text/plain'},415)])
def test_invalid_imports_leave_directory_empty(setup,request_args,status):
    client,owner=setup
    assert client.post(PATH,headers=owner,**request_args).status_code==status
    assert client.get(PATH,headers=owner).json['contacts']==[]


def test_guest_paired_query_remote_and_private_listener_cannot_access_contacts(shared_backend,setup,monkeypatch):
    monkeypatch.setenv('SORA_LOCAL_PAIRING','1')
    client,owner=setup
    row=client.post(PATH,headers=owner,json=fields()).json['contact']
    guest=bearer(sign_in(client,auth.generate_invitation_codes(1)[0]))
    wifi=Client(wifi_app(shared_backend),Response)
    secure={'base_url':'https://192.168.1.2','environ_overrides':{'REMOTE_ADDR':'192.168.1.3'}}
    code=client.post('/api/pairing/code',headers=owner).json['code']
    paired=bearer(wifi.post('/api/pairing/redeem',json={'code':code},**secure).json)
    for headers in (guest,paired):
        assert client.get(PATH,headers=headers).status_code in (401,403,404)
        assert client.post(PATH+'/lookup',headers=headers,json={'query':'Mom'}).status_code in (401,403,404)
        assert client.delete(PATH+'/'+row['id'],headers=headers,json={'revision':1,'confirm':True}).status_code in (401,403,404)
        assert wifi.post(PATH+'/lookup',headers=headers,json={'query':'Mom'},**secure).status_code in (401,403,404)
    assert client.get(PATH,query_string={'token':owner['Authorization'][7:]}).status_code==403
    assert client.get(PATH,headers=owner,environ_overrides={'REMOTE_ADDR':'192.168.1.3'}).status_code==403


def test_real_registry_lookup_and_contact_preparation_cannot_pick_an_ambiguous_name(shared_backend,setup):
    from tools import ToolRegistry
    client,owner=setup
    row=client.post(PATH,headers=owner,json=fields()).json['contact']
    registry=ToolRegistry.auto_discover();lookup=registry.get('lookup_local_contact');prepare=registry.get('prepare_phone_action')
    assert lookup.execute({'query':'Mom'})['status']=='error'
    with shared_backend.test_request_context('/api/chat',headers=owner,environ_overrides={'REMOTE_ADDR':'127.0.0.1'}):
        assert auth.check_request() is None
        match=lookup.execute({'query':'Mom'})
        assert match['resolution']=='single' and NUMBER not in json.dumps(match)
        args={'kind':'call','message':'','contact_query':'Mom','contact_id':row['id'],'contact_revision':1}
        result=prepare.execute(args)
        assert result['status']=='ok' and result['request']['recipient_label']=='Amma'
        assert result['request']['state']=='draft' and NUMBER not in json.dumps(result)
        assert prepare.execute({**args,'number':NUMBER})['status']=='error'
        assert prepare.execute({**args,'confirm_selection':True})['status']=='error'
        assert prepare.execute({**args,'contact_query':None})['status']=='error'
        assert prepare.execute({**args,'contact_revision':True})['status']=='error'
    client.post(PATH,headers=owner,json=fields(display_name='Other',number='+12025550101'))
    with shared_backend.test_request_context('/api/chat',headers=owner,environ_overrides={'REMOTE_ADDR':'127.0.0.1'}):
        assert auth.check_request() is None
        assert lookup.execute({'query':'Mom'})['resolution']=='ambiguous'
        assert prepare.execute(args)['status']=='error'
        assert prepare.execute({**args,'contact_query':None})['status']=='error'


def test_owner_clear_all_covers_selected_contacts_and_contact_drafts(shared_backend,setup):
    import core,storage
    from pathlib import Path
    client,owner=setup
    row=client.post(PATH,headers=owner,json=fields()).json['contact']
    client.post(PHONE+'/from-contact',headers=owner,json={'request_id':str(uuid4()),'kind':'call','message':'',
        'contact_id':row['id'],'contact_revision':1,'confirm_selection':True})
    with shared_backend.test_request_context('/api/clear-all-records',headers=owner):
        assert auth.check_request() is None
        directory=Path(storage.get_data_dir())
        assert (directory/'selected_contacts.sqlite3').is_file()
        assert core.clear_all_records('Clear All')['ok']
        assert not (directory/'selected_contacts.sqlite3').exists()
        assert not (directory/'local_phone_actions.sqlite3').exists()
