"""Actual chat-route named drafts: no model, implicit selection or communication."""
from io import BytesIO
from uuid import uuid4
from unittest.mock import Mock

import pytest
import auth
from test_shared_memory_backend import bearer, shared_backend, sign_in  # noqa: F401

CONTACTS='/api/local-contacts'
PHONE='/api/phone-drafts/local'
NUMBER='+12025550100'


@pytest.fixture
def owner(shared_backend,monkeypatch):
    import core
    monkeypatch.setattr(core,'receive_chat_message',Mock(side_effect=AssertionError('Must not call model')))
    client=shared_backend.test_client()
    headers=bearer(auth.get_or_create_local_single_device_user())
    row=client.post(CONTACTS,headers=headers,json={'request_id':str(uuid4()),'display_name':'Synthetic Amma',
        'number':NUMBER,'aliases':['Mom','মা'],'confirm':True}).json['contact']
    return client,headers,row


def chat(client,headers,text,**kwargs):
    return client.post('/api/chat',headers=headers,json={'text':text},**kwargs)


@pytest.mark.parametrize('kind,message',[('call',''),('sms','  Tea for you.\nচা\n  ')])
def test_exact_name_drafts_preserve_message_retry_and_snapshot(owner,kind,message):
    client,headers,contact=owner
    identity=str(uuid4())
    command=f'/phone local contact {kind} {identity} ＭＯＭ'+ ('\n'+message if kind=='sms' else '')
    result=chat(client,headers,command)
    assert result.status_code==200,result.json
    row=result.json['request']
    assert result.json['kind']=='local_phone_command' and result.json['communication_sent'] is False
    assert row['number']==NUMBER and row['recipient_label']=='Synthetic Amma' and row['message']==message
    assert row['state']=='draft' and result.json['created'] is True
    assert chat(client,headers,command).json['created'] is False
    edited=client.put(CONTACTS+'/'+contact['id'],headers=headers,json={'revision':1,'display_name':'Updated',
        'number':'+12025550101','aliases':['Mom'],'confirm':True})
    assert edited.status_code==200
    assert chat(client,headers,command).status_code==409  # never silently retarget a retry
    assert client.get(PHONE+'/'+identity,headers=headers).json['request']==row
    assert client.get('/api/chat/history',headers=headers).json==[]


def test_lookup_masks_numbers_and_supports_full_names_and_explicit_aliases(owner):
    client,headers,_=owner
    for query in ['Synthetic Amma','ＭＯＭ','মা']:
        result=chat(client,headers,'/phone local lookup '+query)
        assert result.status_code==200 and result.json['resolution']=='single'
        assert NUMBER not in result.get_data(as_text=True)
    result=chat(client,headers,f'/phone local contact call {uuid4()} Synthetic Amma')
    assert result.status_code==200 and result.json['request']['recipient_label']=='Synthetic Amma'
    assert len(client.get(PHONE,headers=headers).json['requests'])==1


@pytest.mark.parametrize('query',['Missing','Syn','Mom extra'])
def test_unknown_partial_or_extra_words_do_not_prepare(owner,query):
    client,headers,_=owner
    result=chat(client,headers,f'/phone local contact call {uuid4()} {query}')
    assert result.status_code==409
    assert client.get(PHONE,headers=headers).json['requests']==[]


def test_ambiguous_and_racing_contact_change_refused(owner,monkeypatch):
    from local_contacts import ContactStore
    client,headers,contact=owner
    original=ContactStore.resolve
    def stale(self,*args,**kwargs):
        raise __import__('local_phone_actions').PhoneActionError('Selected contact changed; look it up again.',409)
    monkeypatch.setattr(ContactStore,'resolve',stale)
    assert chat(client,headers,f'/phone local contact call {uuid4()} Mom').status_code==409
    monkeypatch.setattr(ContactStore,'resolve',original)
    client.post(CONTACTS,headers=headers,json={'request_id':str(uuid4()),'display_name':'Another',
        'number':'+12025550101','aliases':['Mom'],'confirm':True})
    assert chat(client,headers,'/phone local lookup Mom').json['resolution']=='ambiguous'
    assert chat(client,headers,f'/phone local contact call {uuid4()} Mom').status_code==409
    assert client.get(PHONE,headers=headers).json['requests']==[]


@pytest.mark.parametrize('command',[
    '/phone local contact call not-a-uuid Mom',
    '/phone local contact call {id} Mom\nunwanted body',
    '/phone local contact sms {id} Mom',
    '/phone local contact send {id} Mom',
    '/phone local contact call {id}',
    '/phone local lookup Mom\nunwanted body',
])
def test_invalid_commands_never_create_or_call_model(owner,command):
    client,headers,_=owner
    assert chat(client,headers,command.format(id=uuid4())).status_code==400
    assert client.get(PHONE,headers=headers).json['requests']==[]


def test_owner_boundary_attachments_and_removed_contact(owner,shared_backend):
    client,headers,row=owner
    command=f'/phone local contact call {uuid4()} Mom'
    guest=bearer(sign_in(client,auth.generate_invitation_codes(1)[0]))
    for text in [command,'/phone local lookup Mom']:
        assert chat(client,guest,text).status_code in (401,403,404)
        assert chat(client,headers,text,environ_overrides={'REMOTE_ADDR':'192.168.1.3'}).status_code==403
        assert client.post('/api/chat',query_string={'token':headers['Authorization'][7:]},json={'text':text}).status_code in (401,403)
    assert client.post('/api/chat',headers=headers,data={'text':command,'image':(BytesIO(b'test'),'test.png')}).status_code==400
    assert client.delete(CONTACTS+'/'+row['id'],headers=headers,json={'revision':1,'confirm':True}).status_code==200
    assert chat(client,headers,command).status_code==409
    assert client.get(PHONE,headers=headers).json['requests']==[]
