import json
from pathlib import Path
import re
import subprocess
import pytest

ROOT=Path(__file__).resolve().parents[1]


def test_exact_contact_command_routes_to_native_without_model_or_history():
    html=(ROOT/'templates/index.html').read_text()
    function=re.search(r'async function sendCompanionMessage\(\) \{[\s\S]*?\n\}',html).group()
    script='''
const vm=require('vm'), assert=require('assert');
const fn=JSON.parse(require('fs').readFileSync(0,'utf8'));
async function run(native, text='/contacts add') {
 let picks=0,replies=[],bubbles=0;
 const context={textInput:{value:text,style:{}},window:{},
  fetch:()=>{throw Error('No API/model request allowed')},
  addCompanionUserBubble:()=>{bubbles++;throw Error('ordinary path')},
  addCompanionReplyBubble:(reply)=>replies.push(reply),scrollCompanionChatToBottom:()=>{}};
 if(native==='ok')context.window.MiruAndroid={selectContact:()=>picks++};
 if(native==='throws')context.window.MiruAndroid={selectContact:()=>{throw Error('private details')}};
 let error=null;try{await vm.runInNewContext(fn+';sendCompanionMessage()',context)}catch(e){error=e.message}
 return {picks,replies,bubbles,error};
}
(async()=>{
 assert.equal((await run('ok')).picks,1);
 const unsupported=await run('none');assert.equal(unsupported.picks,0);assert.equal(unsupported.replies.length,1);
 const failed=await run('throws');assert.equal(failed.replies.length,1);assert(!failed.replies[0].includes('private details'));
 const ordinary=await run('ok','/contacts add extra');assert.equal(ordinary.picks,0);assert.equal(ordinary.bubbles,1);
 console.log('Native contact command dispatch: PASS');
})().catch(e=>{console.error(e);process.exit(1)});
'''
    result=subprocess.run(['node','-e',script],input=json.dumps(function),capture_output=True,text=True,timeout=15)
    assert result.returncode==0,result.stdout+result.stderr


def test_contact_access_probe_returns_no_contact_data(shared_backend):
    import auth
    from test_shared_memory_backend import bearer
    client=shared_backend.test_client()
    owner=bearer(auth.get_or_create_local_single_device_user())
    response=client.get('/api/local-contacts/access',headers=owner)
    assert response.status_code==200 and response.json=={'owner':True} and response.cache_control.no_store
    assert client.get('/api/local-contacts/access',query_string={'token':owner['Authorization'][7:]}).status_code==403


from test_shared_memory_backend import shared_backend  # noqa: E402,F401
