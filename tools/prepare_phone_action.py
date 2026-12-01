"""Prepare an exact-number local phone preview; no approval or handoff tool."""
from uuid import uuid4
import sqlite3

from tools.base import BaseTool


class PreparePhoneActionTool(BaseTool):
    name = 'prepare_phone_action'
    description = ('Prepare a phone-local call or SMS draft only when the owner asks. '
                   'Require the exact international number including +country code; ask if unknown. '
                   'For SMS require the owner-supplied message. Do not invent contacts or numbers. '
                   'This creates a preview for owner review, not a call, sent text or Android launch. '
                   'No approval/release authority. Optional request_id is reused only for an identical retry.')
    tags = {'write'}
    input_schema = {'type': 'object', 'additionalProperties': False,
        'required': ['kind', 'number', 'message'], 'properties': {
            'kind': {'type': 'string', 'enum': ['call', 'sms']},
            'number': {'type': 'string', 'pattern': '^\\+[1-9][0-9]{6,14}$'},
            'message': {'type': 'string', 'maxLength': 1000},
            'request_id': {'type': 'string'}}}

    def execute(self, args):
        import skill_agent
        from local_phone_actions import PhoneActionError, PhoneActionStore
        try:
            directory = skill_agent.owner_directory()
            if not isinstance(args, dict) or not {'kind','number','message'} <= set(args) or set(args)-{'kind','number','message','request_id'}:
                raise PhoneActionError('Supply only an exact number, kind, message and optional retry UUID.')
            row, created = PhoneActionStore(directory).create(args.get('request_id', str(uuid4())),
                                                            args['kind'], args['number'], args['message'])
            return {'status': 'ok', 'request': row, 'created': created, 'communication_sent': False,
                    'reply': f"Phone request is {row['state']}; no call or message was sent."}
        except ValueError as error:
            return {'status': 'error', 'message': str(error)}
        except (OSError, sqlite3.Error):
            return {'status': 'error', 'message': 'Phone request storage is unavailable.'}
