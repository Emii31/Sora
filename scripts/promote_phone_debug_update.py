"""Promote a same-identity debug phone update with a verified private backup.

Only the existing approved phone app is eligible. Every existing native library
and synthesis model must match its saved APK. Explicit ASR model/worker replacement
or supplemental pinned wake additions are separately reviewed and cannot be combined.
Never uninstall, clear data or change networks.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import shutil
import subprocess
import tarfile
import time
from uuid import uuid4
import xml.etree.ElementTree as ET
import zipfile

PACKAGE='com.miru.companion.phoneprobe'
ACTIVITY=PACKAGE+'/com.miru.companion.PushToTalkProbeActivity'


class ForegroundNotReady(RuntimeError):
    """Owner switched away before the updater changed app lifecycle state."""


def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for data in iter(lambda:stream.read(1024*1024),b''):h.update(data)
    return h.hexdigest()


def command(args,timeout=30):
    result=subprocess.run(args,capture_output=True,timeout=timeout)
    if result.returncode:raise RuntimeError('Controlled app-update operation failed: '+args[0])
    return result.stdout


def adb(*args,timeout=30):return command(['adb','-d',*map(str,args)],timeout)


def asr_metadata(apk):
    with zipfile.ZipFile(apk) as archive:
        return json.loads(archive.read('assets/debug-voice-models.json'))['whisper.bin']


def validate(candidate,previous,aapt,signer,asr_model=None,wake_additions=None,custom_wake_additions=None,asr_worker=None):
    if asr_worker is not None and any(x is not None for x in (asr_model,wake_additions,custom_wake_additions)):
        raise ValueError('Do not combine ASR worker replacement with another allowance')
    if custom_wake_additions is not None and (asr_model is not None or wake_additions is not None):
        raise ValueError('Do not combine custom wake additions with another replacement allowance')
    versions=[];certs=[]
    for path in (previous,candidate):
        metadata=command([str(aapt),'dump','badging',str(path)]).decode()
        match=re.search(r"^package: name='([^']+)' versionCode='([0-9]+)'",metadata,re.M)
        if not match or match[1]!=PACKAGE:raise ValueError('Both APKs must be the approved phone package')
        versions.append(int(match[2]))
        cert=command([str(signer),'verify','--print-certs',str(path)]).decode()
        certs.append(re.findall(r'certificate SHA-256 digest: ([a-f0-9]{64})',cert))
    if not certs[0] or certs[0]!=certs[1] or versions[1]<versions[0]:raise ValueError('Signing or version mismatch')
    with zipfile.ZipFile(previous) as old,zipfile.ZipFile(candidate) as new:
        libs=[name for name in old.namelist() if name.startswith('lib/arm64-v8a/') and name.endswith('.so')]
        new_libs={name for name in new.namelist() if name.startswith('lib/arm64-v8a/') and name.endswith('.so')}
        if not libs or not set(libs)<=new_libs:
            raise ValueError('An approved native library changed or is missing')
        changed={name for name in libs if hashlib.sha256(old.read(name)).digest()!=hashlib.sha256(new.read(name)).digest()}
        if asr_worker is not None:
            approved=json.loads(Path(asr_worker).read_text())
            worker='lib/arm64-v8a/libvoice_asr.so'
            keys={'library','previous_sha256','candidate_sha256','previous_apk_sha256','candidate_apk_sha256','model_manifest_sha256'}
            if (set(approved)!=keys or approved.get('library')!=worker or changed!={worker} or set(libs)!=new_libs
                    or any(not isinstance(approved[k],str) or not re.fullmatch('[a-f0-9]{64}',approved[k]) for k in keys-{'library'})
                    or digest(previous)!=approved['previous_apk_sha256'] or digest(candidate)!=approved['candidate_apk_sha256']
                    or hashlib.sha256(old.read(worker)).hexdigest()!=approved['previous_sha256']
                    or hashlib.sha256(new.read(worker)).hexdigest()!=approved['candidate_sha256']
                    or old.read('assets/debug-voice-models.json')!=new.read('assets/debug-voice-models.json')
                    or hashlib.sha256(old.read('assets/debug-voice-models.json')).hexdigest()!=approved['model_manifest_sha256']):
                raise ValueError('ASR worker replacement does not match the exact reviewed APKs, worker and unchanged models')
        elif changed:
            raise ValueError('An approved native library changed or is missing')
        extra=new_libs-set(libs)
        wake_asset='assets/foreground-wake/manifest.json'
        if wake_additions is not None:
            if asr_model is not None:raise ValueError('Do not combine wake additions and ASR replacement')
            approved=json.loads(Path(wake_additions).read_text())
            allowed={'lib/arm64-v8a/libvosk.so','lib/arm64-v8a/libjnidispatch.so'}
            if (set(approved)!={'libraries','model_manifest_sha256'} or set(approved['libraries'])!=allowed or extra!=allowed
                    or any(not re.fullmatch('[a-f0-9]{64}',value) for value in approved['libraries'].values())
                    or not re.fullmatch('[a-f0-9]{64}',approved['model_manifest_sha256'])
                    or any(hashlib.sha256(new.read(name)).hexdigest()!=expected for name,expected in approved['libraries'].items())
                    or hashlib.sha256(new.read(wake_asset)).hexdigest()!=approved['model_manifest_sha256']):
                raise ValueError('Wake additions do not match the explicit reviewed manifest')
            metadata=json.loads(new.read(wake_asset))
            if metadata.get('version')!=1 or metadata.get('model')!='vosk-model-small-en-us-0.15' or not metadata.get('files'):
                raise ValueError('Invalid supplemental wake model manifest')
            for name,spec in metadata['files'].items():
                if (not re.fullmatch('[A-Za-z0-9_./-]+',name) or '..' in name or name.startswith('/')
                        or set(spec)!={'size','sha256'} or type(spec['size']) is not int or spec['size']<0):
                    raise ValueError('Invalid supplemental wake asset')
                data=new.read('assets/foreground-wake/model/'+name)
                if len(data)!=spec['size'] or hashlib.sha256(data).hexdigest()!=spec['sha256']:
                    raise ValueError('Supplemental wake model checksum failed')
        elif custom_wake_additions is not None:
            approved=json.loads(Path(custom_wake_additions).read_text())
            allowed={'lib/arm64-v8a/libonnxruntime.so','lib/arm64-v8a/libonnxruntime4j_jni.so'}
            asset='assets/custom-wake/manifest.json'
            if (set(approved)!={'libraries','model_manifest_sha256'} or set(approved['libraries'])!=allowed or extra!=allowed
                    or any(not re.fullmatch('[a-f0-9]{64}',v) for v in approved['libraries'].values())
                    or not re.fullmatch('[a-f0-9]{64}',approved['model_manifest_sha256'])
                    or any(hashlib.sha256(new.read(k)).hexdigest()!=v for k,v in approved['libraries'].items())
                    or hashlib.sha256(new.read(asset)).hexdigest()!=approved['model_manifest_sha256']):
                raise ValueError('Custom wake additions do not match explicit reviewed hashes')
            metadata=json.loads(new.read(asset))
            expected={'models/hey_sora.onnx','models/melspectrogram.onnx','models/embedding_model.onnx','warm_features.f32'}
            if (set(metadata)!={'version','model','threshold','files'} or metadata['version']!=1 or metadata['model']!='hey_sora'
                    or metadata['threshold']!=.3 or set(metadata['files'])!=expected):
                raise ValueError('Invalid custom wake configuration')
            for name,spec in metadata['files'].items():
                if (set(spec)!={'size','sha256'} or type(spec['size']) is not int or not 0<spec['size']<=4*1024*1024
                        or not re.fullmatch('[a-f0-9]{64}',spec['sha256'])):raise ValueError('Invalid custom wake asset')
                data=new.read('assets/custom-wake/'+name)
                if len(data)!=spec['size'] or hashlib.sha256(data).hexdigest()!=spec['sha256']:
                    raise ValueError('Custom wake asset checksum failed')
        elif extra:
            raise ValueError('An unreviewed native library was added')
        if wake_asset in old.namelist():
            if old.read(wake_asset)!=new.read(wake_asset):raise ValueError('Existing wake model manifest changed')
            for name in json.loads(old.read(wake_asset))['files']:
                path='assets/foreground-wake/model/'+name
                if old.read(path)!=new.read(path):raise ValueError('Existing wake model asset changed')
        elif wake_asset in new.namelist() and wake_additions is None:
            raise ValueError('Supplemental wake assets need explicit review')
        custom_asset='assets/custom-wake/manifest.json'
        if custom_asset in old.namelist():
            if old.read(custom_asset)!=new.read(custom_asset):raise ValueError('Existing custom wake manifest changed')
            for name in json.loads(old.read(custom_asset))['files']:
                path='assets/custom-wake/'+name
                if old.read(path)!=new.read(path):raise ValueError('Existing custom wake asset changed')
        elif custom_asset in new.namelist() and custom_wake_additions is None:
            raise ValueError('Custom wake assets need explicit review')
        old_manifest=old.read('assets/debug-voice-models.json');new_manifest=new.read('assets/debug-voice-models.json')
        if asr_model is None:
            if old_manifest!=new_manifest:raise ValueError('The approved model manifest changed')
        else:
            before=json.loads(old_manifest);after=json.loads(new_manifest)
            if (not isinstance(before,dict) or not isinstance(after,dict) or set(before)!=set(after)
                    or 'whisper.bin' not in before
                    or any(before[k]!=after[k] for k in before if k!='whisper.bin')):
                raise ValueError('Only the recognition model manifest entry may change')
            expected=after['whisper.bin']
            if (not isinstance(expected,dict) or set(expected)!={'size','sha256'}
                    or type(expected['size']) is not int or not 0<expected['size']<=512*1024*1024
                    or Path(asr_model).stat().st_size!=expected['size'] or digest(asr_model)!=expected['sha256']):
                raise ValueError('Recognition model does not match the reviewed APK')
    return len(libs)


def private_directory(parent):
    parent=Path(parent)
    details=parent.stat()
    if parent.is_symlink() or not stat.S_ISDIR(details.st_mode) or details.st_uid!=os.getuid() or stat.S_IMODE(details.st_mode)&0o077:
        raise ValueError('Use an owner-only backup directory on a permission-enforcing filesystem')
    target=parent/('phone-update-'+uuid4().hex);target.mkdir(mode=0o700)
    if stat.S_IMODE(target.stat().st_mode)!=0o700:raise ValueError('Backup privacy permissions unavailable')
    return target


def private_json(path,value):
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'w') as stream:
        json.dump(value,stream,indent=2);stream.write('\n');stream.flush();os.fsync(stream.fileno())


def curl(path,token='',nonce='',timeout=12):
    if not re.fullmatch(r'/api/(health|core-memory|chat/history\?limit=200)',path) and path!='/session':raise ValueError('Fixed verification route required')
    port=18682 if path=='/session' else 5001
    config=[f'url = "http://127.0.0.1:{port}{path}"','noproxy = "*"',r'write-out = "\n%{http_code} %{remote_ip}"']
    if token:config.append('header = '+json.dumps('Authorization: Bearer '+token))
    if nonce:config.append('header = '+json.dumps('X-Sora-Probe: '+nonce))
    result=subprocess.run(['adb','-d','shell','-T',f'curl --silent --show-error --max-time {timeout} --config -'],
        input=('\n'.join(config)+'\n').encode(),capture_output=True,timeout=timeout+5)
    if result.returncode:raise RuntimeError('Phone-local verification endpoint unavailable')
    body,_,tail=result.stdout.rpartition(b'\n');parts=tail.decode().split()
    if len(parts)!=2 or parts[1]!='127.0.0.1':raise RuntimeError('Verification did not stay on loopback')
    return int(parts[0]),body


def ready(skip_warmup=False):
    adb('shell','am','start','-n',ACTIVITY,'--ez','skip_speech_warmup','true' if skip_warmup else 'false')
    end=time.monotonic()+90
    while time.monotonic()<end:
        try:
            prefs=ET.fromstring(adb('exec-out','run-as',PACKAGE,'cat','shared_prefs/miru_prefs.xml'))
            fields={item.attrib.get('name'):item.text or '' for item in prefs if item.tag=='string'}
            token=fields.get('miru_auth_token','')
            if fields.get('active_profile_mode')!='local' or not token:raise ValueError('Existing phone-local account required')
            nonce=adb('exec-out','run-as',PACKAGE,'cat','cache/debug-voice-session').decode().strip()
            if re.fullmatch('[a-f0-9]{32}',nonce) and curl('/session',nonce=nonce,timeout=2)[0]==204 and curl('/api/core-memory',token,timeout=2)[0]==200:
                return token
        except (RuntimeError,ValueError,ET.ParseError):pass
        time.sleep(.5)
    raise RuntimeError('The existing phone-local voice runtime did not become ready')


def owned_process_names():
    listing=adb('shell','cmd','package','list','packages','-U',PACKAGE,timeout=10).decode()
    match=re.search(r'^package:'+re.escape(PACKAGE)+r' uid:(\d+)$',listing,re.M)
    if not match:raise RuntimeError('Cannot identify the exact approved app UID')
    raw=adb('shell','ps','-A','-o','UID,PID,NAME',timeout=10).decode()
    rows=[line.split(None,2) for line in raw.splitlines()[1:]]
    if not rows or any(len(row)!=3 or not row[0].isdigit() or not row[1].isdigit() for row in rows):
        raise RuntimeError('Cannot verify app process shutdown')
    return [row[2] for row in rows if row[0]==match[1]]


def quiesce_for_backup():
    state=adb('shell','dumpsys','activity','activities',timeout=10).decode()
    if not any(ACTIVITY in line for line in state.splitlines() if 'topResumedActivity' in line):
        raise ForegroundNotReady('Keep Sora Voice Test foreground for the guarded update')
    # onPause/onStop closes native voice workers before the Java backend stops.
    adb('shell','am','start','-a','android.intent.action.MAIN','-c','android.intent.category.HOME')
    deadline=time.monotonic()+8
    while any(not name.startswith(PACKAGE) for name in owned_process_names()):
        if time.monotonic()>=deadline:raise RuntimeError('Voice workers did not stop; no backup or install attempted')
        time.sleep(.15)
    adb('shell','am','force-stop',PACKAGE)
    deadline=time.monotonic()+3
    while owned_process_names():
        if time.monotonic()>=deadline:raise RuntimeError('Approved app processes remain; no backup or install attempted')
        time.sleep(.15)


def snapshot(token):
    history_status,history=curl('/api/chat/history?limit=200',token)
    memory_status,memory=curl('/api/core-memory',token)
    if history_status!=200 or memory_status!=200:raise RuntimeError('Account verification failed')
    messages=json.loads(history);blocks=json.loads(memory)['blocks']
    if not isinstance(messages,list):raise RuntimeError('Unexpected history response')
    core={key:blocks[key]['content'] for key in ('human','persona')}
    canonical=lambda v:hashlib.sha256(json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    return {'history_sha256':canonical(messages),'core_sha256':canonical(core),'history_count':len(messages)}


def root_directories():
    roots=[]
    for name in ('files','shared_prefs','no_backup','databases','app_webview'):
        result=subprocess.run(['adb','-d','shell','run-as',PACKAGE,'test','-d',name],capture_output=True,timeout=10)
        if result.returncode==0:
            if subprocess.run(['adb','-d','shell','run-as',PACKAGE,'test','-L',name],capture_output=True,timeout=10).returncode==0:
                raise ValueError('Backup root must not be a symlink')
            roots.append(name)
    if 'files' not in roots or 'shared_prefs' not in roots:raise ValueError('Existing private data missing')
    return roots


def tar_digest(roots):
    script='tar -cf - '+' '.join(roots)+' | sha256sum'
    # exec-out preserves this single script argument; do not add shell quotes.
    output=adb('exec-out','run-as',PACKAGE,'sh','-c',script,timeout=240).decode().split()
    if not output or not re.fullmatch('[a-f0-9]{64}',output[0]):raise RuntimeError('Private backup checksum unavailable')
    return output[0]


def backup_data(directory,roots):
    path=directory/'account-data.tar'
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'wb') as stream:
        result=subprocess.run(['adb','-d','exec-out','run-as',PACKAGE,'tar','-cf','-',*roots],stdout=stream,stderr=subprocess.PIPE,timeout=300)
        stream.flush();os.fsync(stream.fileno())
    if result.returncode:raise RuntimeError('Private data backup transfer failed; no update installed')
    checksum=tar_digest(roots)
    if digest(path)!=checksum:raise RuntimeError('Private backup checksum mismatch; no update installed')
    with tarfile.open(path,'r:') as archive:
        for member in archive:
            if member.name.startswith('/') or '..' in Path(member.name).parts:raise ValueError('Invalid backup member')
    return checksum


def replace_asr_weight(model):
    """Copy to a new private staging file, verify it, then atomically replace ASR only."""
    staging='files/debug-voice/.asr-update-'+uuid4().hex+'.part'
    script='test ! -e '+staging+' && umask 077 && cat > '+staging
    try:
        with Path(model).open('rb') as source:
            result=subprocess.run(['adb','-d','exec-in','run-as',PACKAGE,'sh','-c',script],
                stdin=source,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180)
        if result.returncode:raise RuntimeError('Recognition model transfer failed; previous model retained')
        if adb('exec-out','run-as',PACKAGE,'sha256sum',staging).decode().split()[0]!=digest(model):
            raise RuntimeError('Recognition model transfer checksum failed; previous model retained')
        adb('shell','run-as',PACKAGE,'mv',staging,'files/debug-voice/whisper.bin')
        if adb('exec-out','run-as',PACKAGE,'sha256sum','files/debug-voice/whisper.bin').decode().split()[0]!=digest(model):
            raise RuntimeError('Recognition model replacement needs review')
    finally:
        subprocess.run(['adb','-d','shell','run-as',PACKAGE,'rm','-f',staging],capture_output=True,timeout=15)


def promote(candidate,previous,parent,aapt,signer,asr_model=None,wake_additions=None,custom_wake_additions=None,asr_worker=None):
    count=validate(candidate,previous,aapt,signer,asr_model,wake_additions,custom_wake_additions,asr_worker)
    installed=adb('shell','pm','path',PACKAGE).decode().strip().removeprefix('package:')
    if not re.fullmatch(r'/data/app/[A-Za-z0-9_~/=.+-]+/base\.apk',installed):raise ValueError('Unexpected installed APK')
    if adb('shell','sha256sum',installed).decode().split()[0]!=digest(previous):raise ValueError('Installed APK changed; review again')
    if asr_model is not None:
        actual=adb('exec-out','run-as',PACKAGE,'sha256sum','files/debug-voice/whisper.bin').decode().split()[0]
        if actual!=asr_metadata(previous)['sha256']:raise ValueError('Current recognition weights changed; review again')
    directory=private_directory(parent)
    token=ready(True);before=snapshot(token);private_json(directory/'before.json',before)
    try:
        quiesce_for_backup()
        roots=root_directories()
        sizes=adb('exec-out','run-as',PACKAGE,'du','-sk',*roots).decode().splitlines()
        estimated=sum(int(line.split()[0])*1024 for line in sizes)
        if shutil.disk_usage(directory).free<estimated+512*1024*1024:raise ValueError('Insufficient private backup disk space')
        checksum=backup_data(directory,roots)
        private_json(directory/'backup.json',{'roots':roots,'tar_sha256':checksum,'previous_apk_sha256':digest(previous),'candidate_apk_sha256':digest(candidate)})
        fd=os.open(directory,os.O_RDONLY|os.O_DIRECTORY)
        try:os.fsync(fd)
        finally:os.close(fd)
    except Exception as error:
        # Before installation, resume the unchanged app if control is available.
        if not isinstance(error,ForegroundNotReady):
            subprocess.run(['adb','-d','shell','am','start','-n',ACTIVITY],capture_output=True,timeout=15)
        raise
    print('PRIVATE_BACKUP_VERIFIED',flush=True)
    # No uninstall, clear-data, downgrade or credential/model editing.
    result=subprocess.run(['adb','-d','install','-r',str(candidate)],capture_output=True,text=True,timeout=180)
    if result.returncode:raise RuntimeError('In-place install failed; saved APK/private backup retained')
    if tar_digest(roots)!=checksum:raise RuntimeError('Post-install private data differs before launch; stop for review')
    if asr_model is not None:replace_asr_weight(asr_model)
    after=snapshot(ready(True));private_json(directory/'after.json',after)
    if before!=after:raise RuntimeError('Account content changed across update; stop for review with private backup')
    # Start with the normal reviewed warmup behavior for daily use.
    quiesce_for_backup();ready(False)
    return {'ok':True,'same_package_and_signer':True,'approved_native_library_count':count,
            'native_voice_libraries_and_model_manifest_identical':asr_model is None and asr_worker is None,
            'all_native_libraries_identical':wake_additions is None and custom_wake_additions is None and asr_worker is None,
            'all_existing_native_libraries_identical':asr_worker is None,
            'asr_worker_replaced':asr_worker is not None,'unchanged_existing_native_library_count':count-(1 if asr_worker is not None else 0),
            'synthesis_and_other_existing_native_libraries_identical':True,
            'all_model_manifest_entries_identical':asr_model is None,
            'added_supplemental_wake_native_libraries':2 if wake_additions is not None else 0,
            'added_supplemental_custom_wake_native_libraries':2 if custom_wake_additions is not None else 0,
            'all_non_asr_model_manifest_entries_identical':True,
            'asr_model_replaced':asr_model is not None,'asr_model_sha256':digest(asr_model) if asr_model is not None else None,
            'complete_private_backup_verified':True,
            'voice_workers_gracefully_quiesced_before_backup':True,
            'private_data_unchanged_immediately_after_install':True,'conversation_and_core_memory_preserved':True,
            'local_voice_bridge_ready_after_update':True,'no_uninstall_or_data_clear':True,
            'wifi_or_peer_used':False,'live_microphone_or_speech_quality_tested':False,
            'candidate_sha256':digest(candidate),'previous_sha256':digest(previous)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('candidate','previous','private-backup-parent','aapt','apksigner','output'):parser.add_argument('--'+name,type=Path,required=True)
    parser.add_argument('--replace-asr-model',type=Path,help='Explicitly replace recognition weights only, matching the candidate manifest; preserve all synthesis/native bytes')
    parser.add_argument('--allow-wake-additions',type=Path,help='Explicit reviewed hashes for supplemental Vosk/JNA and wake assets only; every existing native/model byte must remain intact')
    parser.add_argument('--allow-custom-wake-additions',type=Path,help='Reviewed supplemental ORT libraries/custom wake assets only; preserves every current native and voice/wake model byte')
    parser.add_argument('--allow-asr-worker-replacement',type=Path,help='Exact reviewed old/new APK and ASR-worker hashes; every other native and all model/wake bytes must match')
    parser.add_argument('--apply',action='store_true');args=parser.parse_args()
    if not args.apply:parser.error('Explicit --apply is required after reviewing candidate and backup destination')
    result=promote(args.candidate,args.previous,args.private_backup_parent,args.aapt,args.apksigner,args.replace_asr_model,args.allow_wake_additions,args.allow_custom_wake_additions,args.allow_asr_worker_replacement)
    args.output.parent.mkdir(parents=True,exist_ok=True);text=json.dumps(result,indent=2)+'\n';args.output.write_text(text);print(text,end='')


if __name__=='__main__':main()
