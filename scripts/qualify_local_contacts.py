"""Qualify selected-contact lookup and phone previews over disposable HTTP."""
import argparse
import json
from pathlib import Path
import tempfile
from uuid import uuid4
import qualify_memory_sync as harness

CONTACTS='/api/local-contacts'
PHONE='/api/phone-drafts/local'
NUMBER='+12025550100'


def rejected(backend,method,path,body,status):
    try:
        backend.request(method,path,body)
    except RuntimeError as error:
        assert f'HTTP {status}' in str(error)
    else:
        raise AssertionError('Invalid contact operation accepted')


def qualify():
    with tempfile.TemporaryDirectory(prefix='sora-selected-contacts-') as temporary:
        backend=harness.Backend(Path(temporary)/'owner')
        try:
            backend.start()
            source={'request_id':str(uuid4()),'display_name':'Amma','number':NUMBER,
                    'aliases':['Mom','মা'],'confirm':True}
            rejected(backend,'POST',CONTACTS,{**source,'confirm':False},400)
            first=backend.request('POST',CONTACTS,source)['contact']
            lookup=backend.request('POST',CONTACTS+'/lookup',{'query':'ＭＯＭ'})
            assert lookup['resolution']=='single' and NUMBER not in json.dumps(lookup)
            selection={'request_id':str(uuid4()),'kind':'sms','message':'Synthetic tea\nচা',
                       'contact_id':first['id'],'contact_revision':1,'confirm_selection':True}
            prepared=backend.request('POST',PHONE+'/from-contact',selection)
            original=prepared['request']
            assert original['state']=='draft' and original['recipient_label']=='Amma'
            assert prepared['communication_sent'] is False and original['number']==NUMBER
            backend.stop();backend.start()
            assert backend.request('POST',CONTACTS+'/lookup',{'query':'মা'})['resolution']=='single'
            update={'revision':1,'display_name':'Updated Amma','number':'+12025550101','aliases':['Mom'],'confirm':True}
            edited=backend.request('PUT',CONTACTS+'/'+first['id'],update)['contact']
            assert edited['revision']==2
            assert backend.request('POST',CONTACTS,source)['contact']==edited
            rejected(backend,'POST',PHONE+'/from-contact',{**selection,'request_id':str(uuid4())},409)
            snapshot=backend.request('GET',PHONE+'/'+original['id'])['request']
            assert snapshot==original
            backend.request('POST',CONTACTS,{**source,'request_id':str(uuid4()),'display_name':'Another Mom'})
            assert backend.request('POST',CONTACTS+'/lookup',{'query':'Mom'})['resolution']=='ambiguous'
            deleted=backend.request('DELETE',CONTACTS+'/'+first['id'],{'revision':2,'confirm':True})['contact']
            assert deleted['deleted'] and 'number' not in deleted
            backend.stop();backend.start()
            assert backend.request('POST',CONTACTS,source)['contact']==deleted
            assert backend.request('GET','/api/chat/history')==[]
            return {'ok':True,'real_http_and_process_restart':True,
                    'explicit_import_confirmation_required':True,'exact_unicode_alias_lookup':True,
                    'lookup_omits_full_numbers':True,'ambiguous_names_visible':True,
                    'stale_contact_revision_rejected':True,'existing_phone_preview_never_retargeted':True,
                    'import_retry_preserves_edits_and_tombstones':True,
                    'android_contact_provider_accessed':False,'real_contacts_read':False,
                    'phone_ui_tested':False,'calls_or_messages_sent':False,'production_data_touched':False}
        finally:
            backend.stop()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    text=json.dumps(qualify(),indent=2)+'\n'
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(text)
    print(text,end='')


if __name__=='__main__':main()
