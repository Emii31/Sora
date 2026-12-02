"""Full native phone enrollment/sync against a disposable pinned TLS peer.

Fresh synthetic app accounts only. A uniquely allocated temporary ADB reverse
mapping connects phone loopback to the laptop's disposable loopback TLS port.
No Activity, real memory, persistent listener or approved voice data is used.
"""
import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile
import hashlib
import ipaddress
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from scripts.qualify_android_reminders import adb,packages,voice_fingerprint,apk_identity,TARGET,TEST
from scripts.qualify_memory_sync import Backend
from scripts.qualify_replica_transport import certificates, run_openssl
from scripts.qualify_replica_enrollment import command
from replica_enrollment import certificate_data

CLASS='com.miru.companion.NativeMemorySyncInstrumentedTest'
CHECKS={'wrong_fingerprint_refused','actual_native_enrollment','four_dataset_transfer','archive_and_journal_read_back',
        'profile_and_token_change_refused','ui_thread_refused','ungranted_dataset_refused',
        'encrypted_profile_resume_after_restart','explicit_reconnect_transfers_new_note',
        'revoked_remote_credential_refused','removed_local_trust_refused','explicit_local_profile_forget'}


def mappings():return set(adb('reverse','--list').splitlines())


def install_fixture(value,package=TARGET,path='files/native-sync-fixture.json'):
    if package not in (TARGET,TEST) or path not in ('files/native-sync-fixture.json','files/native-enrollment-bundle.json'):
        raise ValueError('Use only the fixed synthetic fixture destination')
    adb('shell','run-as',package,'mkdir','-p','files')
    adb('shell','run-as',package,'touch',path);adb('shell','run-as',package,'chmod','600',path)
    result=subprocess.run(['adb','-d','shell','-T','run-as',package,'tee',path],input=json.dumps(value).encode(),
                          capture_output=True,timeout=15)
    if result.returncode:raise RuntimeError('Private synthetic fixture transfer failed')


def case(method,raw_logs):
    result=subprocess.run(['adb','-d','shell','am','instrument','-w','-r','-e','sora_disposable_native_sync_test','1',
        '-e','class',CLASS+'#'+method,TEST+'/androidx.test.runner.AndroidJUnitRunner'],capture_output=True,text=True,timeout=240)
    output=result.stdout+result.stderr;(raw_logs/(method+'.txt')).write_text(output)
    if result.returncode or 'OK (1 test)' not in output or 'FAILURES!!!' in output:
        raise RuntimeError('Native sync device case failed: '+method)


def lan_address(value):
    address=ipaddress.IPv4Address(value)
    if not any(address in ipaddress.IPv4Network(net) for net in ('10.0.0.0/8','172.16.0.0/12','192.168.0.0/16')):
        raise ValueError('Use a specific RFC1918 IPv4 LAN address')
    return str(address)


def lan_certificate(root,ca,address):
    address=lan_address(address)
    extensions=root/'lan.ext';certificate=root/'lan.pem'
    extensions.write_text(f'subjectAltName=IP:{address}\nbasicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\n')
    run_openssl('x509','-req','-in',root/'server.csr','-CA',ca,'-CAkey',root/'ca.key','-CAcreateserial',
                '-days','1','-out',certificate,'-extfile',extensions)
    return certificate


def qualify(apk,test_apk,aapt,raw_logs,*,lan_host=None,phone_wifi=None,lan_port=0,controls_ui=False):
    if (lan_host is None)!=(phone_wifi is None):raise ValueError('Supply both LAN endpoints')
    if type(lan_port) is not int or not 0<=lan_port<=65535 or (lan_host is None and lan_port!=0):
        raise ValueError('Use a valid explicit LAN test port')
    if lan_host is not None:lan_host,phone_wifi=lan_address(lan_host),lan_address(phone_wifi)
    if apk_identity(aapt,apk)!=TARGET or apk_identity(aapt,test_apk)!=TEST:
        raise RuntimeError('Use only disposable standard app/test APKs')
    if {TARGET,TEST}&packages():raise RuntimeError('Refusing to replace existing app or test data')
    voice=voice_fingerprint()
    busy=subprocess.run(['adb','-d','shell','curl','--silent','--max-time','2','http://127.0.0.1:5001/api/health'],capture_output=True,timeout=6)
    if busy.returncode==0:raise RuntimeError('Phone backend port occupied; do not interrupt its owner')
    raw_logs.mkdir(parents=True,exist_ok=True);reverse=None;before=mappings()
    with tempfile.TemporaryDirectory(prefix='sora-native-sync-') as temporary:
        root=Path(temporary);ca,key,cert,_,_=certificates(root)
        if lan_host is not None:cert=lan_certificate(root,ca,lan_host)
        owner=Backend(root/'owner',seed_datasets=True,private_tls=(cert,key),private_bind=lan_host or '127.0.0.1',private_port=lan_port)
        try:
            owner.start()
            adb('install',apk,timeout=120);adb('install',test_apk,timeout=90)
            adb('shell','run-as',TARGET,'mkdir','-p','files');adb('shell','run-as',TARGET,'touch','files/sora-native-sync-test-only')
            case('initializeIndependentReplica',raw_logs)
            if controls_ui:case('emptyOwnerControlsDoNotImportOrConnect',raw_logs)
            identity=json.loads(adb('shell','run-as',TARGET,'cat','files/native-sync-identity.json'))
            invite=root/'invite.json'
            command('manage_private_pairing.py',['--config',owner.config,'--port',owner.port,'issue-replica',identity['replica_id'],
                    '--datasets','core','notes','archive','journals','--out',invite])
            # tcp:0 allocates an unused phone port; --no-rebind never replaces another mapping.
            port=owner.tls_port
            if lan_host is None:
                output=adb('reverse','--no-rebind','tcp:0','tcp:'+str(owner.tls_port))
                if re.fullmatch('[0-9]+',output):reverse='tcp:'+output
                added=mappings()-before
                if len(added)!=1:raise RuntimeError('Unexpected reverse mapping change')
                fields=next(iter(added)).split()
                if len(fields)!=3 or fields[2]!='tcp:'+str(owner.tls_port) or not re.fullmatch('tcp:[0-9]+',fields[1]):
                    raise RuntimeError('Unexpected test reverse mapping')
                if reverse is not None and reverse!=fields[1]:raise RuntimeError('Reverse mapping allocation mismatch')
                reverse=fields[1];port=int(reverse.split(':')[1])
                if not 1024<=port<=65535:raise RuntimeError('Invalid allocated phone test port')
            pem,fingerprint=certificate_data(ca)
            fixture={'invitation':json.loads(invite.read_text()),'origin':f'https://{lan_host or "127.0.0.1"}:{port}',
                     'ca_pem':pem,'ca_sha256':fingerprint,'ui_enrolled':controls_ui}
            install_fixture(fixture)
            if controls_ui:
                install_fixture({'version':1,'origin':fixture['origin'],'invitation':fixture['invitation'],'ca_pem':pem},
                    TEST,'files/native-enrollment-bundle.json')
                case('enrollViaOwnerReview',raw_logs)
            case('enrollAndSynchronizeFourDatasets',raw_logs)
            assert owner.core()['content']=='Synthetic native phone preference'
            assert len(owner.request('GET','/api/notes')['notes'])==7
            assert len(owner.request('GET','/api/pairing/devices')['devices'])==1
            if controls_ui:
                previous_log=(owner.directory/'server.log').read_text(errors='replace')
                case('ownerControlsReviewAndExplicitSync',raw_logs)
                new_log=(owner.directory/'server.log').read_text(errors='replace')[len(previous_log):]
                transfers=[line for line in new_log.splitlines() if '"POST /api/replica-transport/' in line]
                if not transfers or any('/status ' not in line and '/notes/' not in line for line in transfers):
                    raise RuntimeError('Owner UI synchronized an unselected dataset')
            adb('shell','am','force-stop',TARGET)
            case('resumeAndReconnectAfterProcessRestart',raw_logs)
            assert len(owner.request('GET','/api/notes')['notes'])==8
            devices=owner.request('GET','/api/pairing/devices')['devices'];assert len(devices)==1
            owner.request('DELETE','/api/pairing/devices/'+devices[0]['id'])
            case('revokedPeerAndRemovedTrustRefused',raw_logs)
            assert owner.request('GET','/api/pairing/devices')['devices']==[]
            report=json.loads(adb('shell','run-as',TARGET,'cat','files/native-sync-qualification.json'))
            if set(report)!=CHECKS|{'real_memory_accessed'} or any(report[k] is not True for k in CHECKS) or report['real_memory_accessed'] is not False:
                raise RuntimeError('Native sync report incomplete')
            if controls_ui:
                controls=json.loads(adb('shell','run-as',TARGET,'cat','files/native-sync-controls.json'))
                expected={'empty_view_read_only','file_picker_cancel_no_import','ready_view_redacts_credential',
                    'dataset_selection_starts_empty','sync_requires_review_and_confirmation','explicit_ui_sync_succeeds','forget_cancel_preserves_profile',
                    'enrollment_fingerprint_checked','selected_bundle_import_verified','enrollment_requires_confirmation'}
                if set(controls)!=expected or any(v is not True for v in controls.values()):
                    raise RuntimeError('Owner controls report incomplete')
                report['owner_controls']=controls
            if lan_host is not None:
                lines=(owner.directory/'server.log').read_text(errors='replace').splitlines()
                transfers=[line for line in lines if '"POST /api/replica-transport/' in line]
                if not transfers or any(not line.startswith(phone_wifi+' ') for line in transfers):
                    raise RuntimeError('TLS peer did not observe the expected phone Wi-Fi source')
        finally:
            try:
                owner.stop()
            finally:
                try:
                    if reverse is not None:adb('reverse','--remove',reverse)
                finally:
                    installed=packages()
                    for name in (TEST,TARGET):
                        if name in installed:adb('uninstall',name,timeout=45)
    if mappings()!=before:raise RuntimeError('ADB mapping cleanup or preservation failed')
    if {TARGET,TEST}&packages():raise RuntimeError('Temporary test apps not removed')
    if voice_fingerprint()!=voice:raise RuntimeError('Approved voice APK changed')
    return {'ok':True,'physical_native_enrollment_and_sync':True,**report,
        'laptop_verified_phone_core_and_notes':True,'same_credential_resume_single_server_device':True,
        'temporary_adb_reverse_removed':lan_host is None,'adb_reverse_created':lan_host is None,
        'previous_adb_mappings_preserved':True,'test_packages_removed':True,
        'approved_voice_apk_unchanged':True,'approved_voice_data_accessed':False,'foreground_activity_opened':controls_ui,
        'transport':'private Wi-Fi pinned TLS' if lan_host else 'USB-assisted loopback pinned TLS',
        'wifi_data_path_verified':lan_host is not None,'expected_phone_wifi_source_observed':lan_host is not None,
        'usb_connected_for_test_control':True,'fully_unplugged_tested':False,
        'app_apk_sha256':hashlib.sha256(apk.read_bytes()).hexdigest(),'test_apk_sha256':hashlib.sha256(test_apk.read_bytes()).hexdigest()}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('apk','test-apk','aapt','raw-logs','output'):parser.add_argument('--'+key,type=Path,required=True)
    parser.add_argument('--lan-host');parser.add_argument('--phone-wifi')
    parser.add_argument('--lan-port',type=int,default=0)
    parser.add_argument('--controls-ui',action='store_true',help='Requires owner foreground test readiness')
    args=parser.parse_args();text=json.dumps(qualify(args.apk,args.test_apk,args.aapt,args.raw_logs,
        lan_host=args.lan_host,phone_wifi=args.phone_wifi,lan_port=args.lan_port,controls_ui=args.controls_ui),indent=2)+'\n'
    args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(text);print(text,end='')


if __name__=='__main__':main()
