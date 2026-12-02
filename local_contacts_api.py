"""Explicit owner-selected contact imports; agents may only look up/prepare."""
import sqlite3
from flask import Blueprint, abort, jsonify, request
import storage
from local_phone_actions import PhoneActionError
from local_phone_actions_api import body
from local_contacts import ContactStore, prepare_contact_request
from skill_proposals_api import require_laptop_owner

local_contacts_bp = Blueprint('local_contacts',__name__,url_prefix='/api/local-contacts')


@local_contacts_bp.before_request
def guard():
    require_laptop_owner()


@local_contacts_bp.after_request
def private(response):
    response.headers['Cache-Control']='no-store'
    return response


@local_contacts_bp.errorhandler(PhoneActionError)
def invalid(error):
    return jsonify(error=str(error)),error.status


@local_contacts_bp.errorhandler(sqlite3.Error)
def unavailable(error):
    return jsonify(error='Selected contact storage is unavailable.'),503


def confirmed(fields):
    data = body(fields|{'confirm'})
    if data.pop('confirm') is not True:
        raise PhoneActionError('Confirm this selected-contact change explicitly.')
    return data


@local_contacts_bp.post('')
def create():
    data = confirmed({'request_id','display_name','number','aliases'})
    row,created = ContactStore(storage.get_data_dir()).create(**data)
    return jsonify(contact=row,created=created),201 if created else 200


@local_contacts_bp.get('/access')
def access():
    # The blueprint guard checks local owner authority without reading contacts.
    return jsonify(owner=True)


@local_contacts_bp.get('')
def listing():
    offset = request.args.get('offset','0')
    if not offset.isascii() or not offset.isdecimal() or len(offset)>9:
        raise PhoneActionError('Use a nonnegative numeric offset.')
    return jsonify(ContactStore(storage.get_data_dir()).list(int(offset)))


@local_contacts_bp.get('/<uuid:identity>')
def read(identity):
    return jsonify(contact=ContactStore(storage.get_data_dir()).read(str(identity)))


@local_contacts_bp.put('/<uuid:identity>')
def edit(identity):
    data = confirmed({'revision','display_name','number','aliases'})
    return jsonify(contact=ContactStore(storage.get_data_dir()).edit(str(identity),**data))


@local_contacts_bp.delete('/<uuid:identity>')
def delete(identity):
    data = confirmed({'revision'})
    return jsonify(contact=ContactStore(storage.get_data_dir()).delete(str(identity),**data))


@local_contacts_bp.post('/lookup')
def lookup():
    data = body({'query'})
    return jsonify(ContactStore(storage.get_data_dir()).lookup(data['query']))
