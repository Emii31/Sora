"""Explicit voice draft preparation only; native owner review remains mandatory."""
import re
import sqlite3
from uuid import uuid4

from flask import jsonify
from werkzeug.exceptions import HTTPException

import storage
from local_contacts import ContactStore
from local_phone_actions import PhoneActionError
from local_phone_actions_api import chat_response, store
from skill_proposals_api import require_laptop_owner


HELP = ('Say "Prepare a call to my saved contact NAME" or '
        '"Prepare a text to my saved contact NAME saying MESSAGE". '
        'Save a selected contact in Phone requests first. Nothing is called or sent.')


def recognizes(text):
    return bool(re.match(r'prepare (?:a call|a text|an sms)\b|show my phone requests\b', text.strip(), re.I))


def response(text, *, has_attachment, remote_launcher):
    try:
        # Check full owner authority before even looking at account contacts.
        require_laptop_owner()
        if has_attachment or remote_launcher:
            return jsonify(error='Use phone-local requests without attachments or remote forwarding.'), 400
        if len(text.encode('utf-8')) > 8192:
            return jsonify(error='Phone request is too long.'), 413
        if re.fullmatch(r'show my phone requests[.!?]?', text.strip(), re.I):
            pending=store().pending()
            count=len(pending['requests'])
            return jsonify(kind='local_phone_command', communication_sent=False, **pending,
                           reply=f'You have {count} pending phone request' + ('.' if count==1 else 's.')
                           + ' Open Phone requests to review them.')
        call=re.fullmatch(r'prepare a call to my saved contact ([^\n]+?)[.!?]?', text.strip(), re.I)
        sms=re.match(r'prepare (?:a text|an sms) to my saved contact (.+)', text.lstrip(), re.I|re.S)
        if call:
            kind, name, message='call',call[1],''
        elif sms:
            # A saved name may itself contain "saying". Accept exactly one
            # valid split, never silently choose the first matching recipient.
            candidates=[]
            for delimiter in re.finditer(r'\s+saying[:,]?\s', sms[1], re.I):
                name, message=sms[1][:delimiter.start()],sms[1][delimiter.end():]
                if not 1<=len(name.strip())<=80 or not name.isprintable():
                    continue
                variants=[name]
                if name.endswith(','):
                    variants.append(name[:-1])
                for variant in variants:
                    match=ContactStore(storage.get_data_dir()).lookup(variant)
                    if match['resolution']!='none':
                        candidates.append((variant,message,match['resolution']))
            if len(candidates)!=1 or candidates[0][2]!='single':
                raise PhoneActionError('The recipient or message boundary is unclear. Use one exact saved contact name; no request was prepared.',409)
            name,message,_=candidates[0]
            kind='sms'
        else:
            return jsonify(kind='local_phone_command', error=HELP), 400
        command=f'/phone local contact {kind} {uuid4()} {name}' + ('\n'+message if kind=='sms' else '')
        from flask import current_app
        result=current_app.make_response(chat_response(command,has_attachment=False,remote_launcher=False))
        if result.status_code!=200:
            return result
        payload=result.get_json()
        payload['reply']=("I've prepared a call request. Open Phone requests to review it. You still choose Call in your phone app."
                          if kind=='call' else "I've prepared a message draft. Open Phone requests to review the exact contact and text. Nothing has been sent.")
        payload['prepared_only']=True
        return jsonify(payload)
    except PhoneActionError as error:
        return jsonify(kind='local_phone_command',error=str(error)),error.status
    except HTTPException as error:
        return jsonify(kind='local_phone_command',error=error.description),error.code
    except UnicodeError:
        return jsonify(error='Use valid Unicode phone request text.'),400
    except sqlite3.Error:
        return jsonify(error='Phone request storage is unavailable; nothing was automatically called or sent.'),503
