"""Real voice route: exact contact drafts and unchanged review authority."""
from uuid import uuid4
from io import BytesIO
from unittest.mock import Mock
import pytest
import auth
import storage
from test_voice_task_commands import phone, voice, saved_reply  # noqa: F401
from test_shared_memory_backend import shared_backend, bearer  # noqa: F401

CONTACTS='/api/local-contacts'
DRAFTS='/api/phone-drafts/local'


@pytest.fixture
def selected(phone):
    client,headers=phone
    row=client.post(CONTACTS,headers=headers,json={'request_id':str(uuid4()),'display_name':'Synthetic Amma',
        'number':'+12025550100','aliases':['Mom','মা'],'confirm':True}).json['contact']
    return client,headers,row


@pytest.mark.parametrize('name',['Mom','Synthetic Amma','মা'])
def test_spoken_call_prepares_only_and_persists_exact_reply(selected,name):
    client,headers,contact=selected
    result,_=saved_reply(client,headers,voice(client,headers,'Prepare a call to my saved contact '+name+'.'))
    row=result['request']
    assert result['task_status']==200 and result['prepared_only'] is True and result['communication_sent'] is False
    assert row['state']=='draft' and row['released_at'] is None and row['recipient_label']==contact['display_name']
    assert row['number']==contact['number'] and row['message']==''
    assert 'review' in result['reply'] and 'still choose Call' in result['reply']
    assert len(client.get(DRAFTS+'/pending',headers=headers).json['requests'])==1


def test_spoken_sms_preserves_body_and_refuses_ambiguous_delimiter(selected):
    client,headers,_=selected
    message='  Tea for you.\nচা\n  '
    result,_=saved_reply(client,headers,voice(client,headers,'Prepare a text to my saved contact Mom saying '+message))
    assert result['request']['message']==message and result['request']['state']=='draft'
    assert result['communication_sent'] is False and 'Nothing has been sent' in result['reply']
    # Both "Mom" and "Mom saying hello" are saved exact names: never choose one.
    client.post(CONTACTS,headers=headers,json={'request_id':str(uuid4()),'display_name':'Mom saying hello',
        'number':'+12025550101','aliases':[],'confirm':True})
    result,_=saved_reply(client,headers,voice(client,headers,'Prepare a text to my saved contact Mom saying hello saying goodbye'))
    assert result['task_status']==409 and len(client.get(DRAFTS+'/pending',headers=headers).json['requests'])==1


def test_long_message_containing_saying_is_not_a_long_contact_lookup(selected):
    client,headers,_=selected
    text='These are the words '+('x'*90)+' saying hello.'
    result,_=saved_reply(client,headers,voice(client,headers,'Prepare an SMS to my saved contact Mom saying '+text))
    assert result['task_status']==200 and result['request']['message']==text


def test_recognition_comma_is_a_delimiter_only_when_unambiguous(selected):
    client,headers,_=selected
    result,_=saved_reply(client,headers,voice(client,headers,'Prepare a text to my saved contact Mom, saying Hi.'))
    assert result['task_status']==200 and result['request']['message']=='Hi.'
    client.post(CONTACTS,headers=headers,json={'request_id':str(uuid4()),'display_name':'Mom,',
        'number':'+12025550101','aliases':[],'confirm':True})
    result,_=saved_reply(client,headers,voice(client,headers,'Prepare a text to my saved contact Mom, saying Hi.'))
    assert result['task_status']==409
    assert len(client.get(DRAFTS+'/pending',headers=headers).json['requests'])==1


def test_contact_storage_error_is_redacted_without_draft(selected,monkeypatch):
    import sqlite3
    from local_contacts import ContactStore
    client,headers,_=selected
    def fail(*a,**k):raise sqlite3.OperationalError('private path')
    monkeypatch.setattr(ContactStore,'lookup',fail)
    result,_=saved_reply(client,headers,voice(client,headers,'Prepare a text to my saved contact Mom saying Hi.'))
    assert result['task_status']==503 and 'private path' not in result['error']
    assert client.get(DRAFTS,headers=headers).json['requests']==[]


@pytest.mark.parametrize('text',[
    'Prepare a call to my saved contact Missing',
    'Prepare a call to my saved contact Mo',
    'Prepare a call to +12025550100',
    'Prepare a text to my saved contact Mom',
    'Prepare a text to my saved contact Mom saying ',
])
def test_missing_partial_or_malformed_request_does_not_mutate(selected,text):
    client,headers,_=selected
    result,_=saved_reply(client,headers,voice(client,headers,text))
    assert result['task_status']>=400
    assert client.get(DRAFTS,headers=headers).json['requests']==[]


def test_ambiguous_contact_and_contact_race_refuse(selected,monkeypatch):
    from local_contacts import ContactStore
    from local_phone_actions import PhoneActionError
    client,headers,_=selected
    client.post(CONTACTS,headers=headers,json={'request_id':str(uuid4()),'display_name':'Other',
        'number':'+12025550101','aliases':['Mom'],'confirm':True})
    result,_=saved_reply(client,headers,voice(client,headers,'Prepare a call to my saved contact Mom'))
    assert result['task_status']==409
    def fail(*a,**k):raise PhoneActionError('Selected contact changed',409)
    monkeypatch.setattr(ContactStore,'resolve',fail)
    result,_=saved_reply(client,headers,voice(client,headers,'Prepare a call to my saved contact Synthetic Amma'))
    assert result['task_status']==409 and client.get(DRAFTS,headers=headers).json['requests']==[]


def test_voice_preparation_cannot_approve_or_release_and_cli_works(selected):
    client,headers,_=selected
    identity=str(uuid4())
    result,_=saved_reply(client,headers,voice(client,headers,f'/phone local contact call {identity} Mom'))
    assert result['request']['state']=='draft' and result['communication_sent'] is False
    for operation in ['confirm','release','send']:
        result,_=saved_reply(client,headers,voice(client,headers,f'/phone local {operation} {identity}'))
        assert result['task_status']==400
    result,_=saved_reply(client,headers,voice(client,headers,'Show my phone requests'))
    assert '1 pending phone request.' in result['reply']
    assert client.get(DRAFTS+'/'+identity,headers=headers).json['request']['state']=='draft'


def test_owner_guard_runs_before_contact_lookup_and_history(selected,monkeypatch):
    from local_contacts import ContactStore
    client,headers,_=selected
    other=bearer(auth.login_with_code(auth.generate_invitation_codes(1)[0]))
    lookup=Mock(side_effect=AssertionError('Unauthorized contact lookup'))
    monkeypatch.setattr(ContactStore,'lookup',lookup)
    for text in ['Prepare a text to my saved contact Mom saying Hi','Prepare a call to my saved contact Mom','Show my phone requests']:
        assert voice(client,other,text).status_code in (401,403)
    assert lookup.call_count==0 and client.get('/api/chat/history',headers=other).json==[]


def test_history_failure_does_not_reexecute_draft(selected,monkeypatch):
    client,headers,_=selected
    monkeypatch.setattr(storage,'append_voice_exchange',Mock(side_effect=OSError('Synthetic failure')))
    result=voice(client,headers,'Prepare a call to my saved contact Mom')
    assert result.status_code==503
    assert len(client.get(DRAFTS+'/pending',headers=headers).json['requests'])==1


def test_noncommand_does_not_claim_phone_action(selected,monkeypatch):
    import core
    client,headers,_=selected
    model=Mock(return_value={'normal_chat':True});monkeypatch.setattr(core,'receive_chat_message',model)
    for text in ["Don't prepare a call to my saved contact Mom",'Explain how to prepare a call to my saved contact Mom']:
        assert voice(client,headers,text).json=={'normal_chat':True}
    assert client.get(DRAFTS,headers=headers).json['requests']==[]
