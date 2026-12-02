"""Exercise named phone drafts over real disposable HTTP and process restart."""
import argparse
import json
from pathlib import Path
import tempfile
from uuid import uuid4
import qualify_memory_sync as harness


def qualify():
    with tempfile.TemporaryDirectory(prefix='sora-named-phone-') as temporary:
        backend=harness.Backend(Path(temporary)/'owner')
        try:
            backend.start()
            contact=backend.request('POST','/api/local-contacts',{'request_id':str(uuid4()),'display_name':'Synthetic Amma',
                'number':'+12025550100','aliases':['Mom','মা'],'confirm':True})['contact']
            def chat(text):return backend.request('POST','/api/chat',{'text':text})
            lookup=chat('/phone local lookup ＭＯＭ')
            assert lookup['resolution']=='single' and '+12025550100' not in json.dumps(lookup)
            identity=str(uuid4());message='  Synthetic tea\nচা\n  '
            command=f'/phone local contact sms {identity} মা\n'+message
            result=chat(command);row=result['request']
            assert row['state']=='draft' and row['recipient_label']=='Synthetic Amma' and row['message']==message
            assert result['communication_sent'] is False
            backend.stop();backend.start()
            assert chat(command)['created'] is False
            assert backend.request('GET','/api/phone-drafts/local/'+identity)['request']==row
            backend.request('POST','/api/local-contacts',{'request_id':str(uuid4()),'display_name':'Other synthetic',
                'number':'+12025550101','aliases':['Mom'],'confirm':True})
            assert chat('/phone local lookup Mom')['resolution']=='ambiguous'
            try:chat(f'/phone local contact call {uuid4()} Mom')
            except RuntimeError as error:assert 'HTTP 409' in str(error)
            else:raise AssertionError('Ambiguous name selected')
            assert len(backend.request('GET','/api/phone-drafts/local')['requests'])==1
            assert backend.request('GET','/api/chat/history')==[]
            return {'ok':True,'real_http_and_process_restart':True,'exact_alias_lookup':True,
                'masked_lookup':True,'exact_multiline_sms_preserved':True,'draft_only':True,
                'retry_after_restart_reuses_request':True,'ambiguous_name_refused':True,
                'no_chat_history_writes':True,'real_contacts_read':False,'calls_or_messages_sent':False,
                'android_device_tested':False,'production_data_touched':False}
        finally:backend.stop()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();text=json.dumps(qualify(),indent=2)+'\n'
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(text);print(text,end='')


if __name__=='__main__':main()
