"""Bounded voice preparation; never approve, enable, disable or run a skill."""
from hashlib import sha256
import json
import re
import sqlite3
from flask import jsonify
from werkzeug.exceptions import HTTPException
import skill_chat
import skill_proposals
import skill_proposals_api
import storage

HELP = ('Say "Show my skills", "Create a text checklist skill called Packing", or '
        '"Create a note checklist skill called Shopping". Use Skills on the phone to review, approve or run.')


def recognizes(text):
    value=text.strip()
    return skill_chat.is_skill_command(value) or bool(re.match(
        r"(?:(?:show|list) my skills?\b|(?:create|draft|make)\b.{0,45}\bskill\b|"
        r"(?:approve|run|execute|enable|disable)\s+(?:(?:my|this|a|the)\s+)?skill\b)", value, re.I))


def response(text, *, has_attachment, remote_launcher):
    try:
        skill_proposals_api.require_laptop_owner()
        if has_attachment or remote_launcher:
            return jsonify({'kind':'skill_command','error':'Use skill preparation on this phone without attachments.'}),400
        if len(text.encode('utf-8'))>4096:
            return jsonify({'kind':'skill_command','error':'Use a short skill name and one request.'}),400
        value=text.strip()
        if skill_chat.is_skill_command(value):
            words=value.split()
            if len(words)>=2 and words[1] in {'list','read','preview'} and '\n' not in value and '\r' not in value:
                return skill_chat.skill_chat_response(value,has_attachment=False,remote_launcher=False)
            return jsonify({'kind':'skill_command','error':'Voice cannot approve or run skills. Open Skills for explicit review.'}),400
        if re.fullmatch(r'(?:show|list) my skills[.!?]?',value,re.I):
            page=skill_proposals.list_proposals(storage.get_data_dir(),0)
            names=[f"{row['name']} ({row['status']})" for row in page['proposals'][:5]]
            reply='You have no skills yet. Ask me to prepare a checklist skill.' if not names else 'Your skills: '+'; '.join(names)+'. Open Skills to review them.'
            return jsonify({'kind':'skill_command','reply':reply,**page})
        creation=re.fullmatch(r'create (?:a )?(text|note) checklist skill (?:called|named) ([^\r\n]+?)[.!?]?',value,re.I)
        if not creation or re.search(r'\band\s+(?:approve|run|execute|enable|disable)\b',creation[2],re.I):
            return jsonify({'kind':'skill_command','error':HELP}),400
        kind,name=creation[1].lower(),creation[2]
        settings={'heading':''}
        if kind=='note':settings['title']=name
        proposed=skill_proposals.validate_proposal({'schema_version':1,'skill_id':'spoken-template','name':name,
            'description':'Reusable checklist from text supplied by its owner.','capability':'notes.checklist' if kind=='note' else 'text.checklist','settings':settings})
        identity=json.dumps([proposed['name'],proposed['capability'],proposed['settings']],sort_keys=True,ensure_ascii=False,separators=(',',':')).encode('utf-8')
        proposed['skill_id']='spoken-'+sha256(identity).hexdigest()[:32]
        saved,created=skill_proposals.submit_proposal(storage.get_data_dir(),proposed)
        reply=(f"I've prepared “{saved['name']}” for review. Open Skills to approve it. Nothing was run."
               if saved['status']=='pending' else 'That exact skill already exists and is approved. Open Skills to review or run it. Nothing ran now.')
        return jsonify({'kind':'skill_command','reply':reply,'proposal':saved,'created':created})
    except HTTPException as error:
        return jsonify({'kind':'skill_command','error':error.description}),error.code
    except (ValueError,UnicodeError) as error:
        return jsonify({'kind':'skill_command','error':str(error) if isinstance(error,ValueError) and not isinstance(error,UnicodeError) else 'Use valid Unicode skill text.'}),400
    except sqlite3.Error:
        return jsonify({'kind':'skill_command','error':'Skill storage is unavailable. Refresh Skills before retrying.'}),503
