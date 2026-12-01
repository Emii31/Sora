"""Qualify durable phone-local requests over disposable real HTTP backends."""
import argparse
import json
from pathlib import Path
import tempfile
from uuid import uuid4

import qualify_memory_sync as harness

PATH = '/api/phone-drafts/local'


def qualify():
    original = harness.SERVER_CODE
    clock_fixture = '''
import local_phone_actions_api
RealStore = local_phone_actions_api.PhoneActionStore
local_phone_actions_api.PhoneActionStore = lambda directory: RealStore(directory, clock=lambda: int(Path(sys.argv[1]).with_name('clock').read_text()))
'''
    marker = "server = make_server('127.0.0.1', 0, app.app)"
    assert original.count(marker) == 1
    harness.SERVER_CODE = original.replace(marker, clock_fixture+'\n'+marker)
    try:
        with tempfile.TemporaryDirectory(prefix='sora-phone-actions-') as temporary:
            backend = harness.Backend(Path(temporary)/'owner')
            clock = backend.directory/'clock'
            clock.write_text('1000')
            try:
                backend.start()
                payload = {'request_id':str(uuid4()), 'kind':'sms', 'number':'+12025550100', 'message':'Tea\nচা'}
                created = backend.request('POST', PATH, payload)
                row = created['request']
                url = PATH+'/'+row['id']
                assert row['state'] == 'draft' and created['communication_sent'] is False
                assert backend.request('POST', PATH, payload)['created'] is False
                assert len(backend.request('GET', PATH+'/pending')['requests']) == 1
                backend.stop()
                backend.start()
                assert backend.request('GET', url)['request'] == row
                approval = {'revision':1, 'digest':row['digest'], 'confirm':True}
                try:
                    backend.request('POST', url+'/release', approval)
                except RuntimeError as error:
                    assert 'HTTP 409' in str(error)
                else:
                    raise AssertionError('Unconfirmed request released')
                assert backend.request('POST', url+'/confirm', approval)['request']['state'] == 'confirmed'
                release = backend.request('POST', url+'/release', {**approval,'revision':2})
                assert release['released'] is True and release['descriptor']['message'] == payload['message']
                assert release['communication_sent'] is False
                backend.stop()
                backend.start()
                repeated = backend.request('POST', url+'/release', {**approval,'revision':2})
                assert repeated['released'] is False and repeated['descriptor'] is None
                cancelled = backend.request('POST', PATH, {**payload,'request_id':str(uuid4())})['request']
                backend.request('POST', PATH+'/'+cancelled['id']+'/cancel', {'revision':1})
                expiring = backend.request('POST', PATH, {**payload,'request_id':str(uuid4())})['request']
                clock.write_text('1600')
                assert backend.request('GET', PATH+'/'+expiring['id'])['request']['state'] == 'expired'
                assert backend.request('GET', PATH+'/pending')['requests'] == []
                assert backend.request('GET', '/api/chat/history') == []
                return {'ok':True, 'real_http_and_process_restart':True,
                        'no_laptop_pairing_or_model_required':True, 'exact_preview_persisted':True,
                        'unconfirmed_release_denied':True, 'release_once_after_restart':True,
                        'cancellation_and_expiry_remove_pending':True,
                        'phone_ui_launched':False, 'calls_placed':0, 'messages_sent':0,
                        'production_data_touched':False}
            finally:
                backend.stop()
    finally:
        harness.SERVER_CODE = original


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    report = json.dumps(qualify(), indent=2)+'\n'
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(report)
    print(report, end='')


if __name__ == '__main__':
    main()
