from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import hashlib
import json
import sqlite3
from uuid import uuid4
import pytest

from local_contacts import ContactStore, prepare_contact_request
from local_phone_actions import PhoneActionError, PhoneActionStore

NUMBER='+12025550100'


def add(store,name='Amma',aliases=None,number=NUMBER,identity=None):
    return store.create(identity or str(uuid4()),name,number,['Mom','মা'] if aliases is None else aliases)[0]


def test_explicit_aliases_unicode_exact_matching_and_no_full_number_lookup(tmp_path):
    store=ContactStore(tmp_path)
    row=add(store)
    for query in ['AMMA','  mom  ','ＭＯＭ','মা']:
        result=store.lookup(query)
        assert result['resolution']=='single' and result['candidates'][0]['id']==row['id']
        assert NUMBER not in json.dumps(result)
    for query in ['Mo','Am','Mother']:
        assert store.lookup(query)['resolution']=='none'
    assert store.path.stat().st_mode & 0o777 == 0o600


def test_ambiguity_blocks_agent_choice_but_explicit_owner_selection_can_prepare(tmp_path):
    store=ContactStore(tmp_path)
    first=add(store)
    second=add(store,'Work Mom',aliases=['Mom'],number='+12025550101')
    assert store.lookup('Mom')['resolution']=='ambiguous'
    for candidate in [first,second]:
        with pytest.raises(PhoneActionError) as error:
            prepare_contact_request(tmp_path,str(uuid4()),'call','',candidate['id'],1,query='Mom')
        assert error.value.status==409
    assert PhoneActionStore(tmp_path).list()['requests']==[]
    chosen,_=prepare_contact_request(tmp_path,str(uuid4()),'sms','Tea',second['id'],1)
    assert chosen['number']=='+12025550101' and chosen['recipient_label']=='Work Mom'
    assert chosen['state']=='draft'


def test_import_replay_preserves_later_edits_and_deletion_tombstone(tmp_path):
    store=ContactStore(tmp_path)
    row=add(store)
    edited=store.edit(row['id'],1,'Amma Updated','+12025550101',['Mom'])
    repeated,created=store.create(row['id'],'Amma',NUMBER,['Mom','মা'])
    assert created is False and repeated==edited
    with pytest.raises(PhoneActionError):
        store.create(row['id'],'Different',NUMBER,[])
    deleted=store.delete(row['id'],2)
    assert deleted['deleted'] is True and 'number' not in deleted and 'display_name' not in deleted
    assert store.create(row['id'],'Amma',NUMBER,['Mom','মা'])[0]==deleted
    assert store.lookup('Mom')['resolution']=='none'
    with closing(sqlite3.connect(store.path)) as conn:
        assert conn.execute('SELECT display_name,number,aliases FROM contacts WHERE id=?',(row['id'],)).fetchone()==('','','[]')


def test_stale_resolution_and_existing_preview_snapshot_never_retarget(tmp_path):
    store=ContactStore(tmp_path)
    row=add(store)
    draft,_=prepare_contact_request(tmp_path,str(uuid4()),'call','',row['id'],1,query='Mom')
    store.edit(row['id'],1,'New name','+12025550101',[])
    with pytest.raises(PhoneActionError) as error:
        prepare_contact_request(tmp_path,str(uuid4()),'call','',row['id'],1,query='Mom')
    assert error.value.status==409
    unchanged=PhoneActionStore(tmp_path).read(draft['id'])
    assert unchanged['number']==NUMBER and unchanged['recipient_label']=='Amma' and unchanged['digest']==draft['digest']


def test_concurrent_import_and_revisioned_updates(tmp_path):
    store=ContactStore(tmp_path); identity=str(uuid4())
    with ThreadPoolExecutor(max_workers=4) as pool:
        results=list(pool.map(lambda _:store.create(identity,'Amma',NUMBER,['Mom']),range(4)))
    assert sum(created for _,created in results)==1
    def update(number):
        try:
            store.edit(identity,1,'Amma',number,['Mom']);return True
        except PhoneActionError as error:
            assert error.status==409;return False
    with ThreadPoolExecutor(max_workers=4) as pool:
        assert sum(pool.map(update,['+12025550101','+12025550102','+12025550103','+12025550104']))==1


@pytest.mark.parametrize('name,number,aliases',[
    ('',NUMBER,[]),('x'*81,NUMBER,[]),('Amma','911',[]),('Amma',NUMBER,'Mom'),
    ('Amma',NUMBER,['x']*9),('Amma',NUMBER,['']),('Amma',NUMBER,['\ud800']),
    ('Amma',NUMBER,['a\nb']),('Amma','tel:'+NUMBER,[])])
def test_invalid_selected_contact_data_is_rejected(tmp_path,name,number,aliases):
    store=ContactStore(tmp_path)
    with pytest.raises(PhoneActionError):
        store.create(str(uuid4()),name,number,aliases)
    assert store.list()['contacts']==[]


def test_contact_capacity_paging_and_bounded_ambiguous_results(tmp_path,monkeypatch):
    import local_contacts
    monkeypatch.setattr(local_contacts,'MAX_ACTIVE',12)
    store=ContactStore(tmp_path)
    for index in range(12):add(store,f'Name {index}',aliases=['Mom'])
    result=store.lookup('Mom')
    assert result['resolution']=='ambiguous' and result['truncated'] and len(result['candidates'])==10
    with pytest.raises(PhoneActionError) as error:add(store)
    assert error.value.status==429
    for invalid in [True,-1,'0']:
        with pytest.raises(PhoneActionError):store.list(invalid)


def test_contact_stores_are_account_isolated_and_refuse_symlinks(tmp_path):
    store=ContactStore(tmp_path);row=add(store)
    other=tmp_path/'other';other.mkdir();second=ContactStore(other)
    assert second.lookup('Mom')['resolution']=='none'
    with pytest.raises(PhoneActionError):second.resolve(row['id'],1)
    second.path.unlink();second.path.symlink_to(store.path)
    with pytest.raises(PhoneActionError):second.list()


def test_old_phone_store_migrates_without_changing_existing_digests(tmp_path):
    identity=str(uuid4());fields={'id':identity,'kind':'call','number':NUMBER,'message':'','expires_at':2000}
    digest=hashlib.sha256(json.dumps(fields,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
    with closing(sqlite3.connect(tmp_path/'local_phone_actions.sqlite3')) as conn,conn:
        conn.execute('''CREATE TABLE phone_actions (id TEXT PRIMARY KEY,kind TEXT,number TEXT,message TEXT,
            digest TEXT,state TEXT,revision INTEGER,created_at INTEGER,expires_at INTEGER,released_at INTEGER)''')
        conn.execute("INSERT INTO phone_actions VALUES (?,?,?,?,?,'draft',1,1000,2000,NULL)",(identity,'call',NUMBER,'',digest))
    store=PhoneActionStore(tmp_path,clock=lambda:1001)
    row=store.read(identity)
    assert row['digest']==digest and row['recipient_label']==''
    assert store.transition(identity,'confirm',1,digest)['request']['state']=='confirmed'
    assert store.transition(identity,'release',2,digest)['released']


def test_recipient_label_is_covered_by_phone_preview_digest(tmp_path):
    store=ContactStore(tmp_path);row=add(store)
    draft,_=prepare_contact_request(tmp_path,str(uuid4()),'call','',row['id'],1)
    phone=PhoneActionStore(tmp_path)
    with closing(sqlite3.connect(phone.path)) as conn,conn:
        conn.execute('UPDATE phone_actions SET recipient_label=? WHERE id=?',('Someone else',draft['id']))
    with pytest.raises(PhoneActionError):phone.transition(draft['id'],'confirm',1,draft['digest'])
