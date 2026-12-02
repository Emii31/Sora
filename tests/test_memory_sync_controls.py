import json
from pathlib import Path
import re
import subprocess
from uuid import uuid4
import time
import pytest
import android_memory_sync as native
from scripts.prepare_native_memory_invite import prepare
from test_android_memory_sync import prepared  # noqa: F401
from test_replica_enrollment import ca  # noqa: F401


def test_owner_status_and_preview_are_local_only_and_redact_secrets(prepared):
    args,bridge,invite,redeem,peer=prepared
    empty=json.loads(native.status_json(bridge));assert empty=={'phase':'none','local_replica_id':invite['replica_id']}
    bundle=json.dumps({'version':1,'origin':args[2],'invitation':invite,'ca_pem':args[3]})
    preview=json.loads(native.preview_enrollment_json(bridge,bundle,args[4],'Sora phone'))
    assert preview['datasets']==invite['datasets'] and preview['ca_sha256']==args[4]
    assert invite['code'] not in json.dumps(preview) and 'ca_pem' not in preview
    assert bridge.state is None and bridge.identity['peers']==[]
    redeem.assert_not_called();peer.assert_not_called()
    native.enroll(*args);peer.reset_mock();redeem.reset_mock()
    status=json.loads(native.status_json(bridge))
    assert status['phase']=='ready' and 'token' not in json.dumps(status) and 'ca_pem' not in status
    peer.assert_not_called();redeem.assert_not_called()


@pytest.mark.parametrize('change',['fingerprint','fields','version','account'])
def test_bad_preview_cannot_redeem_or_save(prepared,change):
    args,bridge,invite,redeem,peer=prepared
    bundle={'version':1,'origin':args[2],'invitation':invite,'ca_pem':args[3]};fp=args[4]
    if change=='fingerprint':fp='0'*64
    if change=='fields':bundle['token']='must-not-be-accepted'
    if change=='version':bundle['version']=True
    if change=='account':bridge.identity['replica_id']=str(uuid4())
    with pytest.raises(ValueError):native.preview_enrollment_json(bridge,json.dumps(bundle),fp,'Sora phone')
    assert bridge.state is None and bridge.identity['peers']==[]
    redeem.assert_not_called();peer.assert_not_called()


def test_native_invite_export_private_no_overwrite_no_fingerprint_inside(ca,tmp_path):
    invite={'version':1,'code':'q'*32,'expires_at':int(time.time())+300,'replica_id':str(uuid4()),
            'owner_replica_id':str(uuid4()),'datasets':['core','notes']}
    path=tmp_path/'invite.json';path.write_text(json.dumps(invite));path.chmod(0o600)
    out=tmp_path/'native.json';summary=prepare(path,'https://192.168.1.2:5443',ca[0],out)
    assert out.stat().st_mode&0o777==0o600
    bundle=json.loads(out.read_text());assert set(bundle)=={'version','origin','invitation','ca_pem'}
    assert bundle['invitation']==invite and summary['ca_sha256']==ca[1]
    assert invite['code'] not in json.dumps(summary)
    before=out.read_bytes()
    with pytest.raises(FileExistsError):prepare(path,'https://192.168.1.2:5443',ca[0],out)
    assert out.read_bytes()==before


def test_exact_sync_command_opens_native_without_chat_model_or_history():
    html=(Path(__file__).resolve().parents[1]/'templates/index.html').read_text()
    function=re.search(r'async function sendCompanionMessage\(\) \{[\s\S]*?\n\}',html).group()
    script='''
const vm=require('vm'),assert=require('assert'),fn=JSON.parse(require('fs').readFileSync(0,'utf8'));
async function run(native,text='/memory sync'){
 let opened=0,replies=[],ordinary=0;
 const c={textInput:{value:text,style:{}},window:{},fetch:()=>{throw Error('No network')},
 addCompanionReplyBubble:v=>replies.push(v),scrollCompanionChatToBottom:()=>{},
 addCompanionUserBubble:()=>{ordinary++;throw Error('ordinary')}};
 if(native==='ok')c.window.MiruAndroid={memorySyncControls:()=>opened++};
 if(native==='bad')c.window.MiruAndroid={memorySyncControls:()=>{throw Error('private')}};
 try{await vm.runInNewContext(fn+';sendCompanionMessage()',c)}catch(e){}
 return {opened,replies,ordinary};
}
(async()=>{assert.equal((await run('ok')).opened,1);assert.equal((await run('none')).replies.length,1);
 const bad=await run('bad');assert.equal(bad.replies.length,1);assert(!bad.replies[0].includes('private'));
 const extra=await run('ok','/memory sync extra');assert.equal(extra.opened,0);assert.equal(extra.ordinary,1);
 console.log('Owner memory control dispatch PASS')})().catch(e=>{console.error(e);process.exit(1)});
'''
    result=subprocess.run(['node','-e',script],input=json.dumps(function),capture_output=True,text=True,timeout=15)
    assert result.returncode==0,result.stdout+result.stderr
