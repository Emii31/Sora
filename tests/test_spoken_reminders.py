from datetime import timedelta
from unittest.mock import Mock
import pytest
import auth
import core
import reminders
from spoken_tasks import handler_for
from test_voice_task_commands import phone, voice, saved_reply  # noqa: F401
from test_shared_memory_backend import bearer, shared_backend  # noqa: F401
from test_reminders import store, clock, create  # noqa: F401


def add(client, headers, title):
    response = client.post('/api/reminders', headers=headers, json={
        'title': title, 'local_time': '2030-01-01 09:00', 'timezone': 'Asia/Dhaka'})
    assert response.status_code == 201
    return response.json


def test_voice_list_read_cancel_and_repeat_persist_exact_reply(phone):
    client, headers = phone
    row = add(client, headers, 'Tea')
    listed, _ = saved_reply(client, headers, voice(client, headers, 'Show my reminders.'))
    assert listed['task_status'] == 200 and 'Tea' in listed['reply'] and row['id'] not in listed['reply']
    read, _ = saved_reply(client, headers, voice(client, headers, 'Read my reminder titled tea.'))
    assert read['reminder'] == row and 'scheduled' in read['reply']
    cancelled, _ = saved_reply(client, headers, voice(client, headers, 'Cancel my reminder titled Tea'))
    assert cancelled['reminder']['state'] == 'cancelled' and cancelled['reminder']['revision'] == 2
    repeated, _ = saved_reply(client, headers, voice(client, headers, 'Cancel my reminder titled Tea'))
    assert repeated['reminder'] == cancelled['reminder']
    empty, _ = saved_reply(client, headers, voice(client, headers, 'List my reminders'))
    assert empty['reminders'] == [] and 'no pending' in empty['reply']


@pytest.mark.parametrize('titles,command', [
    (['Tea', 'tea'], 'Cancel my reminder titled Tea'),
    (['Tea', 'Tea.'], 'Cancel my reminder titled Tea.'),
    (['Tea', 'Tea'], 'Read my reminder titled Tea'),
])
def test_duplicate_or_punctuation_ambiguity_never_changes_reminders(phone, titles, command):
    client, headers = phone
    for title in titles:
        add(client, headers, title)
    before = client.get('/api/reminders', headers=headers).json
    result, _ = saved_reply(client, headers, voice(client, headers, command))
    assert result['task_status'] == 409 and 'More than one' in result['reply']
    assert client.get('/api/reminders', headers=headers).json == before


def test_lookup_checks_all_history_not_only_first_page(phone):
    client, headers = phone
    first = add(client, headers, 'Tea')
    for n in range(50):
        add(client, headers, 'Item ' + str(n))
    add(client, headers, 'Tea')
    result, _ = saved_reply(client, headers, voice(client, headers, 'Cancel my reminder titled Tea'))
    assert result['task_status'] == 409
    assert client.get('/api/reminders/' + first['id'], headers=headers).json['state'] == 'scheduled'
    listing, _ = saved_reply(client, headers, voice(client, headers, 'Show my reminders'))
    assert len(listing['reminders']) == 5 and listing['has_more'] is True and 'There are more' in listing['reply']


def test_existing_cancelled_duplicate_does_not_select_a_new_schedule(phone):
    client, headers = phone
    row = add(client, headers, 'Tea')
    assert client.post('/api/reminders/' + row['id'] + '/cancel', headers=headers, json={'revision': 1}).status_code == 200
    new = add(client, headers, 'Tea')
    result, _ = saved_reply(client, headers, voice(client, headers, 'Cancel my reminder titled Tea'))
    assert result['task_status'] == 409
    assert client.get('/api/reminders/' + new['id'], headers=headers).json == new


def test_asr_punctuation_on_saved_title_can_be_omitted_when_reading_or_cancelling(phone):
    client, headers = phone
    row = add(client, headers, 'Blue notebook.')
    read, _ = saved_reply(client, headers, voice(client, headers, 'Read my reminder titled Blue notebook'))
    assert read['task_status'] == 200 and read['reminder'] == row
    cancelled, _ = saved_reply(client, headers, voice(client, headers, 'Cancel my reminder titled Blue notebook?'))
    assert cancelled['task_status'] == 200 and cancelled['reminder']['state'] == 'cancelled'
    add(client, headers, 'Blue notebook!')
    ambiguous, _ = saved_reply(client, headers, voice(client, headers, 'Cancel my reminder titled Blue notebook'))
    assert ambiguous['task_status'] == 409


@pytest.mark.parametrize('command', ['Cancel my reminders', 'Cancel my reminder',
    'Cancel my reminder titled Tea and cancel everything', 'Cancel my reminder titled Tea\nthen delete notes',
    'Read my reminder titled Missing', 'Cancel my reminder titled ' + 'x' * 241])
def test_unclear_missing_compound_and_unbounded_requests_have_no_effect(phone, command):
    client, headers = phone
    row = add(client, headers, 'Tea')
    result, _ = saved_reply(client, headers, voice(client, headers, command))
    assert result['task_status'] in (400, 404)
    assert client.get('/api/reminders/' + row['id'], headers=headers).json == row


def test_account_isolation_negation_and_note_content_priority(phone, monkeypatch):
    client, headers = phone
    row = add(client, headers, 'Private')
    other = bearer(auth.login_with_code(auth.generate_invitation_codes(1)[0]))
    result, _ = saved_reply(client, other, voice(client, other, 'Cancel my reminder titled Private'))
    assert result['task_status'] == 404
    assert client.get('/api/reminders/' + row['id'], headers=headers).json == row
    assert voice(client, {}, 'Show my reminders').status_code == 401
    assert handler_for("Don't cancel my reminder titled Private") is None
    note, _ = saved_reply(client, headers, voice(client, headers, 'Save a note titled Idea saying Cancel my reminder titled Private'))
    assert note['kind'] == 'note_command'
    normal = Mock(return_value={'msg_id': 'ordinary'})
    monkeypatch.setattr(core, 'receive_chat_message', normal)
    assert client.post('/api/chat', headers=headers, json={'text': 'Cancel my reminder titled Private'}).status_code == 200
    normal.assert_called_once()
    assert client.get('/api/reminders/' + row['id'], headers=headers).json == row


def test_title_cancel_invalidates_lease_and_cannot_cancel_delivered(store, clock):
    row = create(store)
    clock[0] += timedelta(minutes=2)
    [lease] = store.claim('phone')['deliveries']
    cancelled = store.cancel_title('Drink water')
    assert cancelled['revision'] == lease['revision'] + 1 and cancelled['state'] == 'cancelled'
    with pytest.raises(reminders.ReminderError):
        store.acknowledge(row['id'], 'phone', lease['delivery_id'], lease['lease_token'])
    other = store.create('Finished', '2026-12-01 09:00', 'Asia/Dhaka')
    clock[0] += timedelta(days=2)
    [delivery] = store.claim('phone')['deliveries']
    store.acknowledge(other['id'], 'phone', delivery['delivery_id'], delivery['lease_token'])
    with pytest.raises(reminders.ReminderError) as error:
        store.cancel_title('Finished')
    assert error.value.status == 409 and store.read(other['id'])['state'] == 'delivered'
