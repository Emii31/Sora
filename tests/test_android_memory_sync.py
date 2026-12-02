"""Memory-only enrollment bridge; native encryption qualified separately."""
import json
import time
from copy import deepcopy
from unittest.mock import Mock
from uuid import uuid4
import pytest
import android_memory_sync as native
from test_replica_enrollment import ca  # noqa: F401


class Bridge:
    def __init__(self,identity):
        self.identity=identity;self.state=None;self.active=True;self.saved=[]
    def check(self):
        if not self.active:raise ValueError('Account changed')
    def load(self):self.check();return self.state
    def save(self,value):self.check();self.state=value;self.saved.append(json.loads(value))
    def erase(self):self.check();self.state=None
    def request(self,method,route,payload):
        self.check();value=json.loads(payload)
        if (method,route)==('GET','identity'):return json.dumps(self.identity)
        assert (method,route)==('POST','peers')
        peer=value['replica_id']
        if peer not in self.identity['peers']:self.identity['peers'].append(peer)
        return '{"ok":true}'


@pytest.fixture
def prepared(ca,monkeypatch):
    local_id,remote_id=str(uuid4()),str(uuid4())
    bridge=Bridge({'replica_id':local_id,'peers':[]})
    invite={'version':1,'code':'i'*32,'expires_at':int(time.time())+300,'replica_id':local_id,
            'owner_replica_id':remote_id,'datasets':['core','notes']}
    redeem=Mock(return_value={'replica_id':local_id,'owner_replica_id':remote_id,
        'datasets':invite['datasets'],'token':'sora-phone-'+'s'*43})
    peer=Mock();peer.return_value.status.return_value=invite['datasets']
    monkeypatch.setattr(native,'redeem',redeem);monkeypatch.setattr(native,'InlinePeer',peer)
    args=(bridge,json.dumps(invite),'https://192.168.1.2:5443',ca[0].read_text(),ca[1],'Sora synthetic phone')
    return args,bridge,invite,redeem,peer


def test_enrollment_saves_pending_before_trust_then_ready_and_no_credentials_in_summary(prepared):
    args,bridge,invite,redeem,peer=prepared
    summary=json.loads(native.enroll_json(*args))
    assert summary=={'ok':True,'phase':'ready','datasets':['core','notes']}
    assert 'token' not in summary and 'ca_pem' not in summary
    assert [state['phase'] for state in bridge.saved]==['pending','ready']
    assert invite['owner_replica_id'] in bridge.identity['peers']
    assert 'ca_file' not in bridge.saved[0]['profile']
    assert json.loads(native.resume_json(bridge))==summary and redeem.call_count==1
    with pytest.raises(ValueError,match='already exists'):native.enroll(*args)
    assert redeem.call_count==1


def test_interrupted_enrollment_resumes_same_encrypted_credential(prepared):
    args,bridge,invite,redeem,peer=prepared
    peer.return_value.status.side_effect=OSError('offline')
    with pytest.raises(OSError):native.enroll(*args)
    pending=json.loads(bridge.state)
    assert pending['phase']=='pending' and bridge.identity['peers']==[]
    peer.return_value.status.side_effect=None
    assert native.resume(bridge)['ok'] and redeem.call_count==1
    assert json.loads(bridge.state)['profile']==pending['profile']


@pytest.mark.parametrize('case',['fingerprint','origin','expired','account','capacity','grant','credential'])
def test_bad_enrollment_does_not_save_or_approve(prepared,case):
    args,bridge,invite,redeem,peer=prepared;args=list(args)
    if case=='fingerprint':args[4]='0'*64
    if case=='origin':args[2]='http://192.168.1.2'
    if case=='expired':invite['expires_at']=0;args[1]=json.dumps(invite)
    if case=='account':bridge.identity['replica_id']=str(uuid4())
    if case=='capacity':bridge.identity['peers']=[str(uuid4()) for _ in range(32)]
    before=deepcopy(bridge.identity['peers'])
    if case=='grant':redeem.return_value['datasets']=['core']
    if case=='credential':redeem.return_value['token']='not-scoped'
    with pytest.raises(ValueError):native.enroll(*args)
    assert bridge.state is None and bridge.identity['peers']==before
    if case not in ('grant','credential'):redeem.assert_not_called()


def test_rebound_account_changed_grant_and_removed_approval_never_silently_trusted(prepared):
    args,bridge,invite,redeem,peer=prepared;native.enroll(*args)
    bridge.identity['peers']=[]
    with pytest.raises(ValueError,match='approval was removed'):native.resume(bridge)
    assert bridge.identity['peers']==[]
    bridge.identity['peers']=[invite['owner_replica_id']]
    peer.return_value.status.return_value=['core']
    with pytest.raises(ValueError,match='grant changed'):native.resume(bridge)
    bridge.identity['replica_id']=str(uuid4())
    with pytest.raises(ValueError,match='local account'):native.resume(bridge)


def test_sync_explicit_subset_once_no_redeem_and_no_profile_or_memory_in_result(prepared,monkeypatch):
    args,bridge,invite,redeem,peer=prepared;native.enroll(*args)
    result={'ok':True,'datasets':{'notes':{'local_conflicts':1,'remote_conflicts':0}}}
    operation=Mock(return_value=result);monkeypatch.setattr(native,'synchronize',operation)
    assert json.loads(native.sync_once_json(bridge,'["notes"]'))==result
    assert operation.call_count==1 and operation.call_args.args[2]==['notes']
    assert redeem.call_count==1
    before=bridge.state
    operation.side_effect=OSError('offline')
    with pytest.raises(OSError):native.sync_once(bridge,'["notes"]')
    assert operation.call_count==2 and bridge.state==before  # no retry or re-enrollment


@pytest.mark.parametrize('selection',['[]','["archive"]','["notes","notes"]','{}','[1]','null'])
def test_invalid_or_widened_sync_datasets_never_transfer(prepared,monkeypatch,selection):
    args,bridge,invite,redeem,peer=prepared;native.enroll(*args)
    transfer=Mock();monkeypatch.setattr(native,'synchronize',transfer)
    with pytest.raises(ValueError):native.sync_once(bridge,selection)
    transfer.assert_not_called()


def test_pending_corrupt_and_switched_account_state_refused(prepared,monkeypatch):
    args,bridge,invite,redeem,peer=prepared
    with pytest.raises(ValueError,match='Finish'):native.sync_once(bridge,'["core"]')
    native.enroll(*args);good=bridge.state
    state=json.loads(good);state['phase']='pending';bridge.state=json.dumps(state)
    with pytest.raises(ValueError,match='Finish'):native.sync_once(bridge,'["core"]')
    state['ca_sha256']='0'*64;bridge.state=json.dumps(state)
    with pytest.raises(ValueError,match='CA state'):native.resume(bridge)
    bridge.state=good;bridge.active=False
    with pytest.raises(ValueError,match='Account changed'):native.resume(bridge)


def test_explicit_forget_only_removes_local_encrypted_profile(prepared):
    args,bridge,invite,redeem,peer=prepared;native.enroll(*args)
    peers=list(bridge.identity['peers'])
    result=json.loads(native.forget_local_profile_json(bridge))
    assert result=={'ok':True,'remote_credential_revoked':False,'peer_trust_removed':False}
    assert bridge.state is None and bridge.identity['peers']==peers and redeem.call_count==1


def test_removed_local_trust_stops_sync_before_remote_request(prepared,monkeypatch):
    args,bridge,invite,redeem,peer=prepared;native.enroll(*args)
    bridge.identity['peers']=[];peer.reset_mock()
    transfer=Mock();monkeypatch.setattr(native,'synchronize',transfer)
    with pytest.raises(ValueError,match='approval was removed'):native.sync_once(bridge,'["notes"]')
    peer.assert_not_called();transfer.assert_not_called()
