"""Explicit completed-voice reminder review/cancellation, without model inference."""
import re
import sqlite3
from flask import jsonify
from werkzeug.exceptions import HTTPException
import reminders
import reminders_api

HELP = ('Say "Show my reminders", "Read my reminder titled Tea", or '
        '"Cancel my reminder titled Tea". Duplicate titles need review in Reminders.')


def recognizes(text):
    return bool(re.match(r'(?:show|list|read|cancel) my reminders?\b', text.strip(), re.I))


def describe(row):
    return f"{row['title']} — {row['local_time']} ({row['timezone']}); {row['state']}"


def response(text, *, has_attachment, remote_launcher):
    try:
        reminders_api.require_account()
        if has_attachment or remote_launcher:
            raise reminders.ReminderError('Use reminder commands on this phone without attachments.')
        value = text.strip()
        if re.fullmatch(r'(?:show|list) my reminders[.!?]?', value, re.I):
            page = reminders_api.store().spoken_list()
            reply = ('Your pending reminders: ' + '; '.join(describe(row) for row in page['reminders'])
                     if page['reminders'] else 'You have no pending reminders.')
            if page['has_more']:
                # Say this before the bridge's bounded speech-preview truncation.
                reply = 'There are more reminders. These are the first five. ' + reply
            return jsonify({'kind': 'reminder_command', 'reply': reply, **page})
        match = re.fullmatch(r'(read|show|cancel) my reminder titled ([^\r\n]+)', value, re.I)
        if not match:
            raise reminders.ReminderError(HELP)
        store = reminders_api.store()
        row = store.cancel_title(match[2]) if match[1].lower() == 'cancel' else store.read_title(match[2])
        reply = f"Reminder cancelled: {row['title']}." if match[1].lower() == 'cancel' else describe(row)
        return jsonify({'kind': 'reminder_command', 'reply': reply, 'reminder': row})
    except reminders.ReminderError as error:
        return jsonify({'kind': 'reminder_command', 'error': str(error)}), error.status
    except HTTPException as error:
        return jsonify({'kind': 'reminder_command', 'error': error.description}), error.code
    except sqlite3.Error:
        return jsonify({'kind': 'reminder_command', 'error': 'Reminder storage is unavailable; retry when ready.'}), 503
