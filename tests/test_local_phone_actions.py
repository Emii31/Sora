from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
import sqlite3
from uuid import uuid4

import pytest

from local_phone_actions import PhoneActionError, PhoneActionStore, LIFETIME_SECONDS

NUMBER = '+12025550100'


@pytest.fixture
def setup(tmp_path):
    clock = [1000]
    return PhoneActionStore(tmp_path, clock=lambda: clock[0]), clock


def make(store, kind='sms', message='Tea\nচা'):
    return store.create(str(uuid4()), kind, NUMBER, message)[0]


def test_preview_confirmation_release_and_replay_are_durable(setup, tmp_path):
    store, clock = setup
    row = make(store)
    assert row['state'] == 'draft' and row['revision'] == 1
    with pytest.raises(PhoneActionError):
        store.transition(row['id'], 'release', 1, row['digest'])
    confirmed = store.transition(row['id'], 'confirm', 1, row['digest'])['request']
    assert confirmed['state'] == 'confirmed' and confirmed['revision'] == 2
    assert store.transition(row['id'], 'confirm', 1, row['digest'])['request'] == confirmed
    restarted = PhoneActionStore(tmp_path, clock=lambda: clock[0])
    assert restarted.read(row['id']) == confirmed
    released = restarted.transition(row['id'], 'release', 2, row['digest'])
    assert released['released'] and released['request']['state'] == 'released'
    assert released['descriptor'] == {'kind': 'sms', 'number': NUMBER, 'message': 'Tea\nচা'}
    assert restarted.transition(row['id'], 'release', 2, row['digest'])['descriptor'] is None
    assert restarted.create(row['id'], 'sms', NUMBER, 'Tea\nচা')[0]['state'] == 'released'
    assert store.path.stat().st_mode & 0o777 == 0o600


def test_same_uuid_cannot_change_recipient_or_message(setup):
    store, _ = setup
    row = make(store)
    assert store.create(row['id'], 'sms', NUMBER, 'Tea\nচা')[1] is False
    for number, message in [('+12025550101', 'Tea\nচা'), (NUMBER, 'Different')]:
        with pytest.raises(PhoneActionError) as error:
            store.create(row['id'], 'sms', number, message)
        assert error.value.status == 409


def test_expired_request_never_rearms_on_retry(setup):
    store, clock = setup
    row = make(store)
    clock[0] += LIFETIME_SECONDS
    assert store.read(row['id'])['state'] == 'expired'
    with pytest.raises(PhoneActionError):
        store.transition(row['id'], 'confirm', 2, row['digest'])
    assert store.create(row['id'], 'sms', NUMBER, 'Tea\nচা')[0]['state'] == 'expired'


def test_cancel_stale_revision_digest_and_payload_tampering_fail_closed(setup):
    store, _ = setup
    row = make(store)
    for revision, digest in [(2, row['digest']), (1, '0'*64), (True, row['digest'])]:
        with pytest.raises(PhoneActionError):
            store.transition(row['id'], 'confirm', revision, digest)
    assert store.transition(row['id'], 'cancel', 1)['request']['state'] == 'cancelled'
    with pytest.raises(PhoneActionError):
        store.transition(row['id'], 'release', 2, row['digest'])
    row = make(store)
    with closing(sqlite3.connect(store.path)) as conn, conn:
        conn.execute('UPDATE phone_actions SET number=? WHERE id=?', ('+12025550101', row['id']))
    with pytest.raises(PhoneActionError):
        store.transition(row['id'], 'confirm', 1, row['digest'])


@pytest.mark.parametrize('kind,number,message', [
    ('call', '911', ''), ('call', NUMBER+';123', ''), ('call', 'tel:'+NUMBER, ''),
    ('call', NUMBER, 'Body'), ('sms', NUMBER, ''), ('sms', NUMBER, 'x'*1001),
    ('sms', NUMBER, '\ud800'), ('sms', NUMBER, 'a\0b'), ('sms', NUMBER, 'a\tb'),
    ('send', NUMBER, 'Hi'), ([], NUMBER, 'Hi'), ('call', None, '')])
def test_invalid_payloads_never_create_requests(setup, kind, number, message):
    store, _ = setup
    with pytest.raises(PhoneActionError):
        store.create(str(uuid4()), kind, number, message)
    assert store.list()['requests'] == []


def test_concurrent_release_hands_out_exactly_one_descriptor(setup):
    store, _ = setup
    row = make(store, 'call', '')
    store.transition(row['id'], 'confirm', 1, row['digest'])
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda _: store.transition(row['id'], 'release', 2, row['digest']), range(4)))
    assert sum(value['released'] for value in results) == 1
    assert sum(value['descriptor'] is not None for value in results) == 1


def test_account_store_isolation_and_symlink_refusal(setup, tmp_path):
    store, _ = setup
    row = make(store)
    other = tmp_path / 'other'
    other.mkdir()
    separate = PhoneActionStore(other)
    with pytest.raises(PhoneActionError) as error:
        separate.read(row['id'])
    assert error.value.status == 404
    separate.path.unlink()
    separate.path.symlink_to(store.path)
    with pytest.raises(PhoneActionError) as error:
        separate.list()
    assert error.value.status == 503


def test_capacity_and_paging_validation(setup, monkeypatch):
    import local_phone_actions
    monkeypatch.setattr(local_phone_actions, 'MAX_ACTIVE', 1)
    store, _ = setup
    row = make(store)
    with pytest.raises(PhoneActionError) as error:
        make(store)
    assert error.value.status == 429
    store.transition(row['id'], 'cancel', 1)
    make(store)
    for offset in [-1, True, '1']:
        with pytest.raises(PhoneActionError):
            store.list(offset)


def test_pending_feed_does_not_hide_old_active_request_behind_finished_history(setup):
    store, _ = setup
    active = make(store)
    for _ in range(52):
        row = make(store)
        store.transition(row['id'], 'cancel', 1)
    assert active['id'] not in {row['id'] for row in store.list()['requests']}
    assert [row['id'] for row in store.pending()['requests']] == [active['id']]
