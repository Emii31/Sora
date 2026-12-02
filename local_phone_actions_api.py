"""Phone-local owner review and one-time dialer/composer handoff contract."""
import json
import sqlite3

from flask import Blueprint, abort, jsonify, request
from werkzeug.exceptions import HTTPException

import storage
from local_phone_actions import PhoneActionError, PhoneActionStore
from skill_proposals_api import require_laptop_owner

local_phone_actions_bp = Blueprint('local_phone_actions', __name__, url_prefix='/api/phone-drafts/local')


@local_phone_actions_bp.before_request
def guard():
    require_laptop_owner()


@local_phone_actions_bp.after_request
def private(response):
    response.headers['Cache-Control'] = 'no-store'
    return response


@local_phone_actions_bp.errorhandler(PhoneActionError)
def invalid(error):
    return jsonify(error=str(error)), error.status


@local_phone_actions_bp.errorhandler(sqlite3.Error)
def unavailable(error):
    return jsonify(error='Phone request storage is unavailable; retry when ready.'), 503


def body(fields):
    if not request.is_json:
        abort(415)
    raw = request.stream.read(8193)
    if len(raw) > 8192:
        abort(413)
    try:
        value = json.loads(raw)
    except (ValueError, RecursionError):
        raise PhoneActionError('Expected a JSON phone request.') from None
    if not isinstance(value, dict) or set(value) != fields:
        raise PhoneActionError('Supply exactly the documented phone request fields.')
    return value


def store():
    return PhoneActionStore(storage.get_data_dir())


@local_phone_actions_bp.post('')
def create():
    data = body({'request_id', 'kind', 'number', 'message'})
    row, created = store().create(**data)
    return jsonify(request=row, created=created, communication_sent=False), 201 if created else 200


@local_phone_actions_bp.get('')
def listing():
    offset = request.args.get('offset', '0')
    if not offset.isascii() or not offset.isdecimal() or len(offset)>9:
        raise PhoneActionError('Use a nonnegative numeric offset.')
    return jsonify(store().list(int(offset)))


@local_phone_actions_bp.post('/from-contact')
def from_contact():
    from local_contacts import prepare_contact_request
    data = body({'request_id','kind','message','contact_id','contact_revision','confirm_selection'})
    if data.pop('confirm_selection') is not True:
        raise PhoneActionError('Choose the exact saved contact explicitly.')
    row,created = prepare_contact_request(storage.get_data_dir(),**data)
    return jsonify(request=row,created=created,communication_sent=False),201 if created else 200


@local_phone_actions_bp.get('/<uuid:identity>')
def read(identity):
    return jsonify(request=store().read(str(identity)), communication_sent=False)


@local_phone_actions_bp.get('/pending')
def pending():
    return jsonify(store().pending())


@local_phone_actions_bp.post('/<uuid:identity>/<action>')
def transition(identity, action):
    if action not in ('confirm', 'cancel', 'release'):
        abort(404)
    data = body({'revision'} if action=='cancel' else {'revision', 'digest', 'confirm'})
    if action != 'cancel' and data['confirm'] is not True:
        raise PhoneActionError('Confirm the reviewed request explicitly.')
    result = store().transition(str(identity), action, data['revision'], data.get('digest'))
    return jsonify(**result, communication_sent=False)


HELP = ('Use /phone local list, /phone local read REQUEST_UUID, or /phone local '
        'call|sms REQUEST_UUID +INTERNATIONAL_NUMBER. SMS text follows on a new line. '
        'For saved contacts use /phone local lookup EXACT_NAME or /phone local contact '
        'call|sms REQUEST_UUID EXACT_NAME. Only one exact saved name or alias is accepted. '
        'Review/confirm and Android handoff use the owner action interface; this only prepares a draft.')


def is_local_phone_command(text):
    return text.split(maxsplit=2)[:2] == ['/phone', 'local']


def chat_response(text, *, has_attachment, remote_launcher):
    try:
        require_laptop_owner()
        if has_attachment or remote_launcher:
            abort(400, description='Use phone-local commands without attachments or remote forwarding.')
        if len(text.encode('utf-8'))>8192:
            abort(413)
        header, _, message = text.lstrip().partition('\n')
        words = header.split()
        current = store()
        if words == ['/phone', 'local'] and not message.strip():
            result = {'reply': HELP}
        elif words == ['/phone', 'local', 'list'] and not message.strip():
            result = {'reply': 'Phone requests for this local account.', **current.list()}
        elif len(words)==4 and words[2]=='read' and not message.strip():
            result = {'request': current.read(words[3]), 'reply': 'Review this exact phone request.'}
        elif len(words)>=4 and words[2]=='lookup' and not message.strip():
            from local_contacts import ContactStore
            query = header.split(maxsplit=3)[3]
            result = {**ContactStore(storage.get_data_dir()).lookup(query),
                      'reply': 'Saved contact matches only. No phone request was prepared.'}
        elif len(words)>=6 and words[2]=='contact' and words[3] in ('call','sms'):
            from local_contacts import ContactStore, prepare_contact_request
            query = header.split(maxsplit=5)[5]
            matches = ContactStore(storage.get_data_dir()).lookup(query)
            if matches['resolution']!='single':
                raise PhoneActionError('The name must identify exactly one saved contact. '
                                       'Use lookup and review your saved entries; no request was prepared.',409)
            selected = matches['candidates'][0]
            row, created = prepare_contact_request(storage.get_data_dir(),words[4],words[3],message,
                    selected['id'],selected['revision'],query=query)
            result = {'request': row, 'created': created,
                      'reply': f"Phone request is {row['state']}. Review the name and exact number before opening your phone app. No call was placed or message sent."}
        elif len(words)==5 and words[2] in ('call','sms'):
            row, created = current.create(words[3], words[2], words[4], message)
            result = {'request': row, 'created': created,
                      'reply': f"Phone request is {row['state']}. No call was placed or message sent."}
        else:
            abort(400, description=HELP)
        return jsonify(kind='local_phone_command', communication_sent=False, **result)
    except PhoneActionError as error:
        return jsonify(kind='local_phone_command', error=str(error)), error.status
    except HTTPException as error:
        return jsonify(kind='local_phone_command', error=error.description), error.code
    except UnicodeError:
        return jsonify(error='Use valid Unicode phone request text.'), 400
    except sqlite3.Error:
        return jsonify(error='Phone request storage is unavailable; retry when ready.'), 503
