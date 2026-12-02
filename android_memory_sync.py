"""In-memory enrollment/one-shot sync for a native, account-bound encrypted store.

The bridge is app-internal, never a WebView object. Its load/save methods encrypt
state with Android Keystore; request permits only owner-loopback memory routes.
No credential, CA or pending state is written to a Python file.
"""
import hmac
import json
from pathlib import Path
import re
import ssl

from replica_enrollment import EnrollmentError, _certificate_text, _identity, redeem, validate_invitation
from replica_transport import Peer, TransportError, private_origin, synchronize, validate_profile

MAX_STATE = 256 * 1024


def _json(text, limit):
    if not isinstance(text, str) or len(text.encode('utf-8')) > limit:
        raise EnrollmentError('Invalid native sync input size')
    value = json.loads(text)
    if not isinstance(value, dict):
        raise EnrollmentError('Expected a native sync object')
    return value


def _local(bridge):
    def request(method, route, payload=None):
        bridge.check()
        return _json(str(bridge.request(method, route, json.dumps(payload, ensure_ascii=False))), 8*1024*1024)
    return request


def _profile(value):
    fields = {'version', 'origin', 'token', 'local_replica_id', 'remote_replica_id'}
    if not isinstance(value, dict) or set(value) != fields:
        raise EnrollmentError('Invalid encrypted peer profile')
    # Reuse the established CLI contract without creating its placeholder path.
    validate_profile({**value, 'ca_file':'unused-inline-ca.pem'}, Path('/unused-profile'))
    private_origin(value['origin'])
    return dict(value)


def _state(value):
    if (not isinstance(value, dict) or set(value) != {'version','phase','profile','ca_pem','ca_sha256','datasets'}
            or type(value['version']) is not int or value['version'] != 1 or value['phase'] not in ('pending','ready')):
        raise EnrollmentError('Invalid encrypted enrollment state')
    _profile(value['profile'])
    pem, fingerprint = _certificate_text(value['ca_pem'])
    if pem != value['ca_pem'] or fingerprint != value['ca_sha256']:
        raise EnrollmentError('Encrypted CA state does not match')
    from replica_transport import SCOPES
    datasets = value['datasets']
    if (not isinstance(datasets,list) or not datasets
            or any(not isinstance(item,str) or item not in SCOPES for item in datasets)
            or len(set(datasets)) != len(datasets)):
        raise EnrollmentError('Invalid encrypted dataset grant')
    return value


def _load(bridge):
    bridge.check()
    raw = bridge.load()
    return None if raw is None else _state(_json(str(raw), MAX_STATE))


def _save(bridge, state):
    _state(state)
    encoded = json.dumps(state, ensure_ascii=False)
    if len(encoded.encode('utf-8')) > MAX_STATE:
        raise EnrollmentError('Native sync state is too large')
    bridge.check()
    bridge.save(encoded)


class InlinePeer(Peer):
    """The existing verified transport with a CA held only in memory."""
    def __init__(self, state, bridge):
        state = _state(state)
        self.profile = _profile(state['profile'])
        self.host, self.port = private_origin(self.profile['origin'])
        self.context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        self.context.minimum_version = ssl.TLSVersion.TLSv1_2
        self.context.load_verify_locations(cadata=state['ca_pem'])
        self.bridge = bridge

    def request(self, route, payload):
        self.bridge.check()
        return super().request(route, payload)


def _finish(bridge, state):
    local = _local(bridge)
    identity = _identity(local, state['profile']['local_replica_id'])
    # Pending state may resume only for the same local account/replica.
    if state['phase']=='ready' and state['profile']['remote_replica_id'] not in identity['peers']:
        raise EnrollmentError('Peer approval was removed; enroll explicitly again')
    allowed = InlinePeer(state, bridge).status()
    if allowed != state['datasets']:
        raise EnrollmentError('The peer grant changed; review enrollment again')
    _identity(local, state['profile']['local_replica_id'])
    if state['phase']=='pending':
        local('POST','peers',{'replica_id':state['profile']['remote_replica_id']})
        state = {**state, 'phase':'ready'}
        _save(bridge, state)
    return {'ok':True,'phase':'ready','datasets':allowed}


def _enrollment_input(bridge, invitation_json, origin, ca_pem, expected_sha256, name):
    if _load(bridge) is not None:
        raise EnrollmentError('An encrypted enrollment already exists; resume it instead')
    pem, fingerprint = _certificate_text(ca_pem)
    expected = expected_sha256.replace(':','').strip().lower() if isinstance(expected_sha256,str) else ''
    if not re.fullmatch('[a-f0-9]{64}',expected) or not hmac.compare_digest(expected,fingerprint):
        raise EnrollmentError('CA fingerprint mismatch; no invitation was redeemed')
    private_origin(origin)
    invite = validate_invitation(_json(invitation_json,16384))
    if not isinstance(name,str) or not 1<=len(name.strip())<=60 or not name.isprintable():
        raise EnrollmentError('Use a printable device name')
    local = _local(bridge)
    identity = _identity(local, invite['replica_id'])
    if invite['owner_replica_id'] not in identity['peers'] and len(identity['peers'])>=32:
        raise EnrollmentError('Review existing peers before enrolling another')
    return invite, pem, fingerprint


def enroll(bridge, invitation_json, origin, ca_pem, expected_sha256, name='Sora phone'):
    """Called only after native owner review; save resumable state before trust."""
    invite, pem, fingerprint = _enrollment_input(bridge,invitation_json,origin,ca_pem,expected_sha256,name)
    bridge.check()
    response = redeem(origin,pem,invite['code'],name.strip(),invite['replica_id'])
    if (not isinstance(response,dict) or response.get('replica_id') != invite['replica_id']
            or response.get('owner_replica_id') != invite['owner_replica_id']
            or response.get('datasets') != invite['datasets']):
        raise EnrollmentError('Returned grant does not match the reviewed invitation')
    state = {'version':1, 'phase':'pending', 'profile':_profile({'version':1,'origin':origin,
        'token':response.get('token'),'local_replica_id':invite['replica_id'],'remote_replica_id':invite['owner_replica_id']}),
        'ca_pem':pem,'ca_sha256':fingerprint,'datasets':invite['datasets']}
    _save(bridge, state)
    return _finish(bridge, state)


def resume(bridge):
    state = _load(bridge)
    if state is None:
        raise EnrollmentError('No encrypted enrollment exists')
    return _finish(bridge,state)


def sync_once(bridge, datasets_json):
    """One explicit attempt, no listener, silent retries or automatic trust."""
    state = _load(bridge)
    if state is None or state['phase'] != 'ready':
        raise EnrollmentError('Finish encrypted enrollment before syncing')
    if not isinstance(datasets_json,str) or len(datasets_json)>1024:
        raise TransportError('Invalid dataset selection')
    selected = json.loads(datasets_json)
    if (not isinstance(selected,list) or not selected or any(not isinstance(item,str) for item in selected)
            or len(set(selected)) != len(selected) or any(item not in state['datasets'] for item in selected)):
        raise TransportError('Select only explicitly enrolled datasets')
    identity = _identity(_local(bridge), state['profile']['local_replica_id'])
    if state['profile']['remote_replica_id'] not in identity['peers']:
        raise EnrollmentError('Peer approval was removed; review it before syncing')
    peer = InlinePeer(state,bridge)
    if peer.status() != state['datasets']:
        raise EnrollmentError('The peer grant changed; review enrollment again')
    return synchronize(_local(bridge),peer,selected)


# Chaquopy callers receive JSON summaries, never Python reprs or credentials.
def enroll_json(bridge, *args):
    return json.dumps(enroll(bridge, *args))


def resume_json(bridge):
    return json.dumps(resume(bridge))


def sync_once_json(bridge, datasets_json):
    return json.dumps(sync_once(bridge, datasets_json))


def forget_local_profile_json(bridge):
    # Explicit local deletion only. Remote revocation is a separate owner action.
    _local(bridge)('GET','identity')
    bridge.check()
    bridge.erase()
    return json.dumps({'ok':True,'remote_credential_revoked':False,'peer_trust_removed':False})


def status_json(bridge):
    identity = _local(bridge)('GET','identity')
    state = _load(bridge)
    if state is None:
        return json.dumps({'phase':'none','local_replica_id':identity['replica_id']})
    _identity(_local(bridge),state['profile']['local_replica_id'])
    return json.dumps({'phase':state['phase'],'origin':state['profile']['origin'],
        'ca_sha256':state['ca_sha256'],'datasets':state['datasets'],
        'local_replica_id':state['profile']['local_replica_id'],
        'remote_replica_id':state['profile']['remote_replica_id']})


def preview_enrollment_json(bridge,bundle_json,fingerprint,name):
    bundle = _json(bundle_json,192*1024)
    if (set(bundle)!={'version','origin','invitation','ca_pem'}
            or type(bundle['version']) is not int or bundle['version']!=1):
        raise EnrollmentError('Invalid native enrollment bundle')
    invite, _, actual = _enrollment_input(bridge,json.dumps(bundle['invitation']),bundle['origin'],bundle['ca_pem'],fingerprint,name)
    return json.dumps({'origin':bundle['origin'],'ca_sha256':actual,'datasets':invite['datasets'],
        'local_replica_id':invite['replica_id'],'remote_replica_id':invite['owner_replica_id']})
