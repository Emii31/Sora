"""Read only explicitly owner-saved contact candidates, not the OS address book."""
import sqlite3
from tools.base import BaseTool


class LookupLocalContactTool(BaseTool):
    name = 'lookup_local_contact'
    description = ('Look up an exact saved contact name or owner-defined alias for an explicitly requested call/SMS. '
                   'This searches only owner-selected local entries, not Android contacts. '
                   'No guessed or fuzzy match. Results contain IDs/revisions and last-four hints, not full numbers. '
                   'If none, ask the owner to save/select a contact or supply the exact number. '
                   'If ambiguous, ask the owner to choose in the owner interface; never pick the first candidate. '
                   'No call, message or draft is created by lookup.')
    tags = {'read'}
    input_schema = {'type':'object','additionalProperties':False,'required':['query'],
                    'properties':{'query':{'type':'string','minLength':1,'maxLength':80}}}

    def execute(self,args):
        import skill_agent
        from local_contacts import ContactStore
        try:
            directory = skill_agent.owner_directory()
            if not isinstance(args,dict) or set(args)!={'query'}:
                raise ValueError('Supply only an exact contact query.')
            return {'status':'ok',**ContactStore(directory).lookup(args['query']),
                    'communication_sent':False}
        except ValueError as error:
            return {'status':'error','message':str(error)}
        except (OSError,sqlite3.Error):
            return {'status':'error','message':'Selected contact storage is unavailable.'}
