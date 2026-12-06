from hashlib import sha256
from pathlib import Path
import pytest
import auth
from test_shared_memory_backend import bearer, shared_backend  # noqa: F401
from test_note_skill import PROPOSAL


@pytest.fixture
def prepared(shared_backend,tmp_path):
    client=shared_backend.test_client();account=auth.get_or_create_local_single_device_user();headers=bearer(account)
    proposal=client.post('/api/skill-proposals',headers=headers,json=PROPOSAL).json
    path=f"/api/skill-proposals/{proposal['skill_id']}/{proposal['version']}"
    return client,headers,proposal,path,tmp_path/'users'/account['user_id']


def approve(client,headers,proposal,path):
    assert client.post(path+'/approve',headers=headers,json={'digest':proposal['digest'],'confirm':True}).status_code==200


def test_exact_unicode_input_preview_does_not_write_note_or_run(prepared):
    client,headers,row,path,directory=prepared;approve(client,headers,row,path)
    text='  Tea 🌸\r\nBring [charger]\n'
    result=client.post(path+'/preview-input',headers=headers,json={'digest':row['digest'],'text':text})
    assert result.status_code==200 and result.cache_control.no_store
    assert result.json['input_sha256']==sha256(text.encode()).hexdigest()
    assert result.json['markdown']=='## For the trip\n\n- [ ] Tea 🌸\n- [ ] Bring \\[charger\\]\n'
    assert result.json['synthetic'] is False and result.json['side_effects']==['personal_note.create']
    assert result.json['note_title']=='Packing'
    assert not (directory/'personal_notes.sqlite3').exists()
    assert client.post(path+'/preview-input',headers=headers,json={'digest':row['digest'],'text':text+' '}).json['input_sha256']!=result.json['input_sha256']


def test_pending_disabled_and_wrong_digest_cannot_preview_for_execution(prepared):
    client,headers,row,path,_=prepared;body={'digest':row['digest'],'text':'Tea'}
    assert client.post(path+'/preview-input',headers=headers,json=body).status_code==409
    approve(client,headers,row,path)
    assert client.post(path+'/preview-input',headers=headers,json={**body,'digest':'0'*64}).status_code==409
    assert client.put('/api/skill-proposals/packing-note/control',headers=headers,json={'mode':'disabled','revision':0,'confirm':True}).status_code==200
    assert client.post(path+'/preview-input',headers=headers,json=body).status_code==409


@pytest.mark.parametrize('text',['', 'x'*4097, '\n'.join(['x']*41), 'bad\x00text', '\ud800', None, 1])
def test_invalid_inputs_are_refused_without_note_effect(prepared,text):
    client,headers,row,path,directory=prepared;approve(client,headers,row,path)
    assert client.post(path+'/preview-input',headers=headers,json={'digest':row['digest'],'text':text}).status_code==400
    assert not (directory/'personal_notes.sqlite3').exists()


def test_preview_needs_local_owner_and_exact_body(prepared):
    client,headers,row,path,_=prepared;approve(client,headers,row,path);body={'digest':row['digest'],'text':'Tea'}
    assert client.post(path+'/preview-input',json=body).status_code in (401,403)
    assert client.post(path+'/preview-input',headers=headers,json=body,environ_overrides={'REMOTE_ADDR':'192.0.2.1'}).status_code==403
    assert client.post(path+'/preview-input',headers=headers,json={**body,'confirm':True}).status_code==400
