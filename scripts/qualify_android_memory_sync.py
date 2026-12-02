"""Exercise the native memory-only bridge contract over disposable real TLS.

The bridge here uses memory, not Android Keystore. Android encryption/device
qualification is separate; this qualifier never claims physical phone coverage.
"""
import argparse
import json
from pathlib import Path
import tempfile
from qualify_memory_sync import Backend
from qualify_replica_transport import certificates
from qualify_replica_enrollment import command
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import android_memory_sync as native
from replica_enrollment import certificate_data


class Bridge:
    def __init__(self, backend):self.backend=backend;self.state=None
    def check(self):pass
    def load(self):return self.state
    def save(self,state):self.state=state
    def request(self,method,route,payload):
        return json.dumps(self.backend.request(method,'/api/memory-sync/'+route,json.loads(payload)))


def qualify():
    with tempfile.TemporaryDirectory(prefix='sora-inline-sync-') as temporary:
        root=Path(temporary);ca,key,cert,wrong_cert,other_ca=certificates(root)
        owner=Backend(root/'owner',seed_datasets=True,private_tls=(cert,key));phone=Backend(root/'phone')
        try:
            owner.start();phone.start();bridge=Bridge(phone)
            identity=phone.request('GET','/api/memory-sync/identity')['replica_id']
            invite=root/'invite.json'
            command('manage_private_pairing.py',['--config',owner.config,'--port',owner.port,'issue-replica',identity,
                    '--datasets','core','notes','archive','journals','--out',invite])
            pem,fingerprint=certificate_data(ca)
            args=(bridge,invite.read_text(),f'https://127.0.0.1:{owner.tls_port}',pem,fingerprint,'Synthetic native phone')
            try:native.enroll(*args[:4],'0'*64,args[5])
            except ValueError:pass
            else:raise AssertionError('Wrong fingerprint accepted')
            assert bridge.state is None and owner.request('GET','/api/pairing/devices')['devices']==[]
            # Loss after encrypted-state save is simulated at the bridge boundary.
            original=native.InlinePeer.status
            def offline(self):raise OSError('Synthetic interruption after redemption')
            native.InlinePeer.status=offline
            try:
                try:native.enroll(*args)
                except OSError:pass
                else:raise AssertionError('Synthetic interruption missing')
            finally:native.InlinePeer.status=original
            pending=bridge.state
            assert json.loads(pending)['phase']=='pending'
            assert len(owner.request('GET','/api/pairing/devices')['devices'])==1
            # Recreate the adapter with only its encrypted-store payload representation.
            bridge=Bridge(phone);bridge.state=pending
            assert native.resume(bridge)['ok']
            assert json.loads(bridge.state)['profile']==json.loads(pending)['profile']
            assert len(owner.request('GET','/api/pairing/devices')['devices'])==1
            phone.edit('Synthetic phone memory')
            result=native.sync_once(bridge,'["core","notes","archive","journals"]')
            assert set(result['datasets'])=={'core','notes','archive','journals'}
            assert owner.core()['content']=='Synthetic phone memory'
            assert len(phone.request('GET','/api/notes')['notes'])==6
            device=owner.request('GET','/api/pairing/devices')['devices'][0]
            owner.request('DELETE','/api/pairing/devices/'+device['id'])
            try:native.sync_once(bridge,'["notes"]')
            except ValueError:pass
            else:raise AssertionError('Revoked peer accepted')
            return {'ok':True,'real_tls_loopback':True,'separate_disposable_accounts':True,
                'wrong_fingerprint_prevents_redemption':True,'pending_state_resume_without_redeeming_again':True,
                'four_dataset_sync':True,'revoked_grant_refused':True,
                'profile_ca_and_pending_state_kept_in_memory':True,'native_keystore_tested':False,
                'physical_phone_tested':False,'production_data_touched':False}
        finally:phone.stop();owner.stop()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();text=json.dumps(qualify(),indent=2)+'\n'
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(text);print(text,end='')


if __name__=='__main__':main()
