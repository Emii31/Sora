from unittest.mock import Mock
import pytest
import core
from spoken_tasks import handler_for
from test_voice_task_commands import phone,voice,saved_reply  # noqa: F401
from test_shared_memory_backend import shared_backend  # noqa: F401


def test_pending_preparation_and_exact_repeat_are_saved_for_existing_bridge(phone):
    client,headers=phone
    first,_=saved_reply(client,headers,voice(client,headers,'Create a note checklist skill called Shopping.'))
    assert first['task_status']==200 and first['proposal']['status']=='pending'
    assert first['proposal']['capability']=='notes.checklist' and first['proposal']['settings']['title']=='Shopping'
    assert 'Nothing was run' in first['reply']
    second,_=saved_reply(client,headers,voice(client,headers,'Create a note checklist skill called Shopping'))
    assert second['created'] is False and second['proposal']==first['proposal']
    assert len(client.get('/api/skill-proposals',headers=headers).json['proposals'])==1
    assert client.get('/api/notes',headers=headers).json['notes']==[]
    listing,_=saved_reply(client,headers,voice(client,headers,'Show my skills.'))
    assert 'Shopping (pending)' in listing['reply'] and 'Open Skills' in listing['reply']


def test_text_skill_and_already_approved_repeat_never_run(phone):
    client,headers=phone
    result,_=saved_reply(client,headers,voice(client,headers,'Create a text checklist skill called Packing'))
    row=result['proposal'];assert row['capability']=='text.checklist' and row['settings']=={'heading':''}
    assert client.post(f"/api/skill-proposals/{row['skill_id']}/1/approve",headers=headers,json={'digest':row['digest'],'confirm':True}).status_code==200
    repeated,_=saved_reply(client,headers,voice(client,headers,'Create a text checklist skill called Packing'))
    assert repeated['proposal']['status']=='approved' and 'already exists and is approved' in repeated['reply']
    assert client.get('/api/notes',headers=headers).json['notes']==[]


@pytest.mark.parametrize('command',['Approve my skill Shopping','Run my skill Shopping','Enable my skill Shopping','Disable my skill Shopping',
    '/skill run shopping 1 digest uuid\nTea','Create a note checklist skill called Shopping and run it','Create a Python skill called Danger','Create a checklist skill'])
def test_ambiguous_unsupported_and_authority_actions_are_not_executed(phone,command):
    client,headers=phone
    result,_=saved_reply(client,headers,voice(client,headers,command))
    assert result['task_status']==400
    assert client.get('/api/skill-proposals',headers=headers).json['proposals']==[]
    assert client.get('/api/notes',headers=headers).json['notes']==[]


@pytest.mark.parametrize('text',["Don't create a note checklist skill called Shopping",'I like learning new skills','Can you explain skills?',
    'I created a skill yesterday'])
def test_mentions_and_negation_are_not_skill_commands(text):
    assert handler_for(text) is None


def test_note_content_is_not_hijacked_and_typed_text_stays_conversational(phone,monkeypatch):
    client,headers=phone
    result,_=saved_reply(client,headers,voice(client,headers,'Save a note titled Ideas saying Create a note checklist skill called Shopping'))
    assert result['kind']=='note_command' and client.get('/api/skill-proposals',headers=headers).json['proposals']==[]
    normal=Mock(return_value={'msg_id':'ordinary'});monkeypatch.setattr(core,'receive_chat_message',normal)
    assert client.post('/api/chat',headers=headers,json={'text':'Create a note checklist skill called Shopping'}).status_code==200
    normal.assert_called_once();assert client.get('/api/skill-proposals',headers=headers).json['proposals']==[]


def test_spoken_preparation_requires_local_owner_and_bounded_name(phone):
    client,headers=phone
    request={'text':'Create a note checklist skill called Shopping','turn_complete':True,'voice_reply':True}
    assert client.post('/api/chat',json=request).status_code in (401,403)
    failed,_=saved_reply(client,headers,voice(client,headers,'Create a text checklist skill called '+'x'*81))
    assert failed['task_status']==400 and client.get('/api/skill-proposals',headers=headers).json['proposals']==[]
