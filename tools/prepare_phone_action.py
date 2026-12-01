"""Prepare an exact-number local phone preview; no approval or handoff tool."""
from uuid import uuid4
import sqlite3

from tools.base import BaseTool


class PreparePhoneActionTool(BaseTool):
    name = 'prepare_phone_action'
    description = ('Prepare a phone-local call or SMS draft only when the owner asks. '
                   'Require the exact international number including +country code; ask if unknown. '
                   'For SMS require the owner-supplied message. Do not invent contacts or numbers. '
                   'Alternatively use lookup_local_contact and provide its single exact match with '
                   'contact_query, contact_id and contact_revision; ambiguous names cannot be chosen by this tool. '
                   'This creates a preview for owner review, not a call, sent text or Android launch. '
                   'No approval/release authority. Optional request_id is reused only for an identical retry.')
    tags = {'write'}
    input_schema = {'type': 'object', 'additionalProperties': False,
        'required': ['kind', 'message'],
        'oneOf': [{'required':['number']},{'required':['contact_query','contact_id','contact_revision']}],
        'properties': {
            'kind': {'type': 'string', 'enum': ['call', 'sms']},
            'number': {'type': 'string', 'pattern': '^\\+[1-9][0-9]{6,14}$'},
            'message': {'type': 'string', 'maxLength': 1000},
            'request_id': {'type': 'string'},
            'contact_query': {'type':'string','maxLength':80},
            'contact_id': {'type':'string'}, 'contact_revision': {'type':'integer'}}}

    def execute(self, args):
        import skill_agent
        from local_phone_actions import PhoneActionError, PhoneActionStore
        try:
            directory = skill_agent.owner_directory()
            if not isinstance(args,dict):
                raise PhoneActionError('Supply a phone draft object.')
            fields = set(args)-{'request_id'}
            direct = fields=={'kind','number','message'}
            selected = fields=={'kind','message','contact_query','contact_id','contact_revision'}
            identity = args.get('request_id',str(uuid4()))
            if direct:
                row,created = PhoneActionStore(directory).create(identity,args['kind'],args['number'],args['message'])
            elif selected:
                from local_contacts import prepare_contact_request
                if not isinstance(args['contact_query'],str):
                    raise PhoneActionError('Use the exact nonblank contact query from lookup.')
                row,created = prepare_contact_request(directory,identity,args['kind'],args['message'],
                        args['contact_id'],args['contact_revision'],query=args['contact_query'])
            else:
                raise PhoneActionError('Use either an exact number or a single looked-up contact, never both.')
            receipt = {k:v for k,v in row.items() if k!='number'} if selected else row
            return {'status': 'ok', 'request': receipt, 'created': created, 'communication_sent': False,
                    'reply': f"Phone request is {row['state']}; no call or message was sent."}
        except ValueError as error:
            return {'status': 'error', 'message': str(error)}
        except (OSError, sqlite3.Error):
            return {'status': 'error', 'message': 'Phone request storage is unavailable.'}
