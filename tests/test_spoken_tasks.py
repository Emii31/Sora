from datetime import datetime, timedelta, timezone
from unittest.mock import Mock
import pytest
import auth
import core
import reminders
from spoken_tasks import handler_for
from test_voice_task_commands import phone, voice, saved_reply  # noqa: F401
from test_shared_memory_backend import shared_backend  # noqa: F401
from test_shared_memory_backend import bearer


def test_spoken_note_save_read_and_short_list_preserve_content(phone):
    client, headers = phone
    text = 'Save a note titled Shopping saying Buy green tea.\nচা\n'
    row, _ = saved_reply(client, headers, voice(client, headers, text))
    assert row['note']['title'] == 'Shopping' and row['note']['content'] == 'Buy green tea.\nচা\n'
    read, _ = saved_reply(client, headers, voice(client, headers, 'Read my note titled shopping.'))
    assert read['reply'] == 'Shopping: Buy green tea.\nচা\n'
    listing, _ = saved_reply(client, headers, voice(client, headers, 'Show my notes.'))
    assert listing['reply'] == 'Your notes: Shopping.' and row['note']['id'] not in listing['reply']


def test_duplicate_and_missing_titles_never_choose_or_modify_notes(phone):
    client, headers = phone
    for content in ['First', 'Second']:
        voice(client, headers, 'Save a note titled Tea saying '+content)
    r, _ = saved_reply(client, headers, voice(client, headers, 'Read my note titled Tea'))
    assert r['task_status'] == 409 and 'More than one' in r['error']
    r, _ = saved_reply(client, headers, voice(client, headers, 'Read my note titled Missing'))
    assert r['task_status'] == 404
    assert len(client.get('/api/notes', headers=headers).json['notes']) == 2


def test_title_lookup_is_account_scoped_and_note_content_is_not_executed(phone):
    client, headers = phone
    body = 'Remind me in two minutes to drink tea'
    created, _ = saved_reply(client, headers, voice(client, headers, "Save a note titled Tea' OR 1=1 -- saying "+body))
    assert created['note']['content'] == body and client.get('/api/reminders', headers=headers).json['reminders'] == []
    other = bearer(auth.login_with_code(auth.generate_invitation_codes(1)[0]))
    result, _ = saved_reply(client, other, voice(client, other, "Read my note titled Tea' OR 1=1 --"))
    assert result['task_status'] == 404 and body not in result['reply']


def test_long_note_uses_honest_bounded_speech_preview_without_truncating_data(phone):
    client, headers = phone
    content = 'I remember this detail. ' * 100
    created, _ = saved_reply(client, headers, voice(client, headers, 'Save a note titled Long memory saying '+content))
    read, _ = saved_reply(client, headers, voice(client, headers, 'Read my note titled Long memory'))
    assert read['spoken_preview'] is True and len(read['reply']) <= 230
    assert "only the beginning" in read['reply'] and content in read['task_reply']
    assert read['note']['content'] == content
    assert client.get('/api/notes/'+created['note']['id'], headers=headers).json['content'] == content


@pytest.mark.parametrize('text', ['say we note title t time say by green t', '7.Out title shopping saying buy guarantee'])
def test_actual_unclear_dictation_is_not_sent_to_chat_or_saved_as_a_task(phone, text):
    client, headers = phone
    result, _ = saved_reply(client, headers, voice(client, headers, text))
    assert result['task_status'] == 400 and "haven't saved anything" in result['reply']
    assert client.get('/api/notes', headers=headers).json['notes'] == []


def test_clear_title_and_say_variants_work_without_guessing_title_spelling(phone):
    client, headers = phone
    created, _ = saved_reply(client, headers, voice(client, headers, 'Save a note title Tea time say Buy green tea'))
    assert created['note']['title'] == 'Tea time' and created['note']['content'] == 'Buy green tea'
    result, _ = saved_reply(client, headers, voice(client, headers, 'Read my note title Tea time'))
    assert result['task_status'] == 200 and result['reply'] == 'Tea time: Buy green tea'
    result, _ = saved_reply(client, headers, voice(client, headers, 'Read my note title t time'))
    assert result['task_status'] == 404  # never silently guess t means Tea


def test_recognition_field_punctuation_does_not_become_part_of_note_title(phone):
    client, headers = phone
    created, _ = saved_reply(client, headers, voice(client, headers, 'Save a note, titled Shopping, saying, Buy green tea.'))
    assert created['note']['title'] == 'Shopping' and created['note']['content'] == 'Buy green tea.'
    read, _ = saved_reply(client, headers, voice(client, headers, 'Read my note, title shopping'))
    assert read['task_status'] == 200 and read['reply'] == 'Shopping: Buy green tea.'


@pytest.mark.parametrize('text', ['Save a note', 'Save a note titled Tea', 'Show my notes and delete them'])
def test_incomplete_spoken_note_requests_do_not_write(phone, text):
    client, headers = phone
    r, _ = saved_reply(client, headers, voice(client, headers, text))
    assert r['task_status'] == 400 and client.get('/api/notes', headers=headers).json['notes'] == []


@pytest.mark.parametrize('text', ["Don't save a note titled Tea saying Test", 'Can you explain notes?', 'I read my note titled Tea yesterday', 'Save a notebook'])
def test_mentions_and_negations_are_not_executed_as_commands(text):
    assert handler_for(text) is None


def test_typed_natural_note_text_still_uses_normal_conversation(phone, monkeypatch):
    client, headers = phone
    normal = Mock(return_value={'msg_id': 'normal'})
    monkeypatch.setattr(core, 'receive_chat_message', normal)
    client.post('/api/chat', headers=headers, json={'text': 'Save a note titled Tea saying Test'})
    assert normal.call_count == 1 and client.get('/api/notes', headers=headers).json['notes'] == []


def test_explicit_timezone_phrase_and_relative_reminder_are_minute_safe(phone, monkeypatch):
    client, headers = phone
    moment = datetime(2026,12,3,8,4,37,tzinfo=timezone.utc)
    monkeypatch.setattr(reminders, 'utc_now', lambda: moment)
    r, _ = saved_reply(client, headers, voice(client, headers, 'Remind me in two minutes to drink tea'))
    assert r['task_status'] == 400 and 'timezone' in r['error']
    r, _ = saved_reply(client, headers, voice(client, headers, 'Set my reminder timezone to asia dhaka.'))
    assert r['task_status'] == 200
    r, _ = saved_reply(client, headers, voice(client, headers, 'Remind me in two minutes to drink tea'))
    due = datetime.fromisoformat(r['reminder']['due_at'])
    assert moment+timedelta(minutes=2) <= due < moment+timedelta(minutes=3)
    assert r['reminder']['local_time'] == '2026-12-03 14:07' and r['reminder']['title'] == 'drink tea'


@pytest.mark.parametrize('phrase', ['Set my reminder timezone to Dhaka', 'Set my reminder timezone to Invalid/Zone', 'Set my reminder timezone'])
def test_timezone_is_not_guessed_or_changed_on_invalid_input(phone, phrase):
    client, headers = phone
    r, _ = saved_reply(client, headers, voice(client, headers, phrase))
    assert r['task_status'] == 400
    assert not client.get('/api/user-settings', headers=headers).json.get('timezone')


@pytest.mark.parametrize('duration', ['0 minutes', '25 hours', 'twenty minutes'])
def test_invalid_relative_duration_does_not_schedule(phone, duration):
    client, headers = phone
    voice(client, headers, 'Set my reminder timezone to Asia/Dhaka')
    r, _ = saved_reply(client, headers, voice(client, headers, 'Remind me in '+duration+' to drink tea'))
    assert r['task_status'] == 400 and client.get('/api/reminders', headers=headers).json['reminders'] == []


def test_relative_schedule_resolves_dst_using_actual_elapsed_time(phone, monkeypatch):
    client, headers = phone
    voice(client, headers, 'Set my reminder timezone to America/New_York')
    moment = datetime(2027,11,7,5,59,tzinfo=timezone.utc)
    monkeypatch.setattr(reminders, 'utc_now', lambda: moment)
    r, _ = saved_reply(client, headers, voice(client, headers, 'Remind me in two minutes to drink tea'))
    assert r['task_status'] == 200 and r['reminder']['fold'] == 1
    assert datetime.fromisoformat(r['reminder']['due_at']) == moment+timedelta(minutes=2)
