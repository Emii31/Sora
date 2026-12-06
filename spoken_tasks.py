"""Bounded explicit spoken commands; no intent guessing or model invocation."""
import re
from zoneinfo import available_timezones
from flask import current_app, jsonify
import notes_chat
import reminders_chat


NOTE_HELP = 'Say "Save a note titled Shopping saying Buy tea", "Show my notes", or "Read my note titled Shopping".'


def handler_for(text):
    from spoken_phone_tasks import recognizes, response
    from local_phone_actions_api import is_local_phone_command, chat_response
    if is_local_phone_command(text):
        return chat_response
    if recognizes(text):
        return response
    if notes_chat.is_note_command(text):
        return notes_chat.note_chat_response
    if reminders_chat.is_reminder_command(text):
        return reminders_chat.reminder_chat_response
    if re.match(r"(?:save (?:a )?note|(?:read|show) my note,?\s+title(?:d)?|(?:show|list) my notes)\b", text.strip(), re.I):
        return spoken_note_response
    if re.match(r"(?:say|save)\b.{0,60}\bnote\b.{0,30}\btitle(?:d)?\b", text.strip(), re.I):
        return unclear_note_response
    if re.match(r"\d[\w.]*\s+title(?:d)?\b.+\b(?:saying|say)\s+\S", text.strip(), re.I):
        return unclear_note_response
    if re.match(r"set my reminder timezone\b", text.strip(), re.I):
        return spoken_timezone_response
    from spoken_reminders import recognizes as reminder_request, response as reminder_response
    if reminder_request(text):
        return reminder_response
    from spoken_skills import recognizes as skill_request, response as skill_response
    if skill_request(text):
        return skill_response
    from spoken_code import recognizes as code_request, response as code_response
    if code_request(text):
        return code_response
    return None


def spoken_note_response(text, **options):
    save = re.fullmatch(r"save (?:a )?note,?\s+title(?:d)?[:,]?\s+(.+?)(?:,\s*|\s+)(?:saying|say)[:,]?\s+(.+)", text.lstrip(), re.I | re.S)
    read = re.fullmatch(r"(?:read|show) my note,?\s+title(?:d)?[:,]?\s+(.+?)[.!?]?", text.strip(), re.I)
    listing = re.fullmatch(r"(?:show|list) my notes[.!?]?", text.strip(), re.I)
    if save:
        command = '/note add ' + save[1] + '\n' + save[2]
    elif read:
        command = '/note read-title ' + read[1]
    elif listing:
        command = '/note list'
    else:
        return jsonify({'kind': 'note_command', 'error': NOTE_HELP}), 400
    response = current_app.make_response(notes_chat.note_chat_response(command, **options))
    if response.status_code != 200:
        return response
    payload = response.get_json()
    if listing:
        titles = [n['title'] for n in payload['notes'][:5]]
        payload['reply'] = 'You have no saved notes.' if not titles else 'Your notes: ' + '; '.join(titles) + '.'
        if len(payload['notes']) > 5 or payload['next_offset'] is not None:
            payload['reply'] += ' There are more notes. Ask me to read one by its title.'
    elif read:
        note = payload['note']
        payload['reply'] = note['title'] + ': ' + note['content']
    return jsonify(payload)


def unclear_note_response(text, **options):
    return jsonify({'kind': 'note_command', 'error': "I couldn't recognize the note request clearly, so I haven't saved anything. Please repeat the save command."}), 400


def spoken_timezone_response(text, **options):
    match = re.fullmatch(r"set my reminder timezone to (.+?)[.!?]?", text.strip(), re.I)
    if not match:
        return jsonify({'kind': 'reminder_command', 'error': 'Say "Set my reminder timezone to Asia/Dhaka".'}), 400
    name = match[1]
    if '/' not in name and len(name.split()) == 2:
        name = '/'.join(name.split())
    matches = [zone for zone in available_timezones() if zone.casefold() == name.casefold()]
    if len(matches) != 1:
        return jsonify({'kind': 'reminder_command', 'error': 'Use an explicit timezone such as Asia/Dhaka. I have not changed your timezone.'}), 400
    return reminders_chat.reminder_chat_response('/reminder timezone ' + matches[0], **options)
