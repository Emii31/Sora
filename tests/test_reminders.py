from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from threading import Barrier

import pytest

from reminders import ReminderError, ReminderStore, schedule_time


@pytest.fixture
def clock():
    return [datetime(2026, 11, 30, 12, tzinfo=timezone.utc)]


@pytest.fixture
def store(tmp_path, clock):
    return ReminderStore(tmp_path, clock=lambda: clock[0])


def create(store, **kwargs):
    return store.create("Drink water", "2026-11-30 18:01", "Asia/Dhaka", **kwargs)


def test_due_utc_and_explicit_timezone_are_preserved_after_reopen(store, tmp_path, clock):
    row = create(store)
    assert row["due_at"] == "2026-11-30T12:01:00+00:00"
    assert row["timezone"] == "Asia/Dhaka" and row["local_time"] == "2026-11-30 18:01"
    assert ReminderStore(tmp_path, clock=lambda: clock[0]).read(row["id"]) == row
    assert store.path.stat().st_mode & 0o777 == 0o600


def test_dst_gap_rejected_and_repeated_time_requires_explicit_fold():
    with pytest.raises(ReminderError, match="does not exist"):
        schedule_time("2027-03-14 02:30", "America/New_York")
    with pytest.raises(ReminderError, match="occurs twice"):
        schedule_time("2027-11-07 01:30", "America/New_York")
    first, _ = schedule_time("2027-11-07 01:30", "America/New_York", 0)
    second, _ = schedule_time("2027-11-07 01:30", "America/New_York", 1)
    assert first == "2027-11-07T05:30:00+00:00" and second == "2027-11-07T06:30:00+00:00"


@pytest.mark.parametrize("title,date,zone,fold", [
    ("", "2026-12-01 09:00", "Asia/Dhaka", None),
    ("x\ny", "2026-12-01 09:00", "Asia/Dhaka", None),
    ("x" * 241, "2026-12-01 09:00", "Asia/Dhaka", None),
    ("x", "2026-11-30 17:59", "Asia/Dhaka", None),
    ("x", "2026-02-30 09:00", "Asia/Dhaka", None),
    ("x", "2026-12-1 09:00", "Asia/Dhaka", None),
    ("x", "2026-12-01 09:00", "", None),
    ("x", "2026-12-01 09:00", "fake/zone", None),
    ("x", "2026-12-01 09:00", "\ud800", None),
    ("x", "2026-12-01 09:00", "Asia/Dhaka", True),
])
def test_invalid_schedules_do_not_write(store, title, date, zone, fold):
    with pytest.raises(ReminderError):
        store.create(title, date, zone, fold=fold)
    assert store.list()["reminders"] == []


def test_edit_and_cancel_reject_stale_revisions_and_invalidate_claim(store, clock):
    row = create(store)
    clock[0] += timedelta(minutes=2)
    [delivery] = store.claim("phone")["deliveries"]
    with pytest.raises(ReminderError) as error:
        store.edit(row["id"], 1, "New", "2026-12-01 09:00", "Asia/Dhaka")
    assert error.value.status == 409
    edited = store.edit(row["id"], delivery["revision"], "New", "2026-12-01 09:00", "Asia/Dhaka")
    assert edited["delivery_id"] != delivery["delivery_id"]
    with pytest.raises(ReminderError):
        store.acknowledge(row["id"], "phone", delivery["delivery_id"], delivery["lease_token"])
    cancelled = store.cancel(row["id"], edited["revision"])
    clock[0] += timedelta(days=2)
    assert cancelled["state"] == "cancelled" and store.claim("phone")["deliveries"] == []


def test_missed_deadline_survives_restart_and_acknowledged_delivery_never_repeats(store, tmp_path, clock):
    row = create(store)
    assert store.claim("phone")["deliveries"] == []
    clock[0] += timedelta(days=2)
    restarted = ReminderStore(tmp_path, clock=lambda: clock[0])
    [delivery] = restarted.claim("phone")["deliveries"]
    assert delivery["id"] == row["id"] and delivery["delivery_id"] == row["delivery_id"]
    assert restarted.claim("other")["deliveries"] == []
    ack = restarted.acknowledge(row["id"], "phone", delivery["delivery_id"], delivery["lease_token"])
    assert ack["state"] == "delivered" and ack["delivered_at"]
    assert restarted.acknowledge(row["id"], "phone", delivery["delivery_id"], delivery["lease_token"]) == ack
    clock[0] += timedelta(days=5)
    assert restarted.claim("phone")["deliveries"] == []


def test_crashed_delivery_is_reclaimed_with_stable_id_and_new_lease(store, clock):
    row = create(store)
    clock[0] += timedelta(minutes=2)
    [first] = store.claim("phone")["deliveries"]
    clock[0] += timedelta(seconds=61)
    with pytest.raises(ReminderError, match="expired"):
        store.acknowledge(row["id"], "phone", first["delivery_id"], first["lease_token"])
    [second] = store.claim("phone")["deliveries"]
    assert first["delivery_id"] == second["delivery_id"] and first["lease_token"] != second["lease_token"]
    with pytest.raises(ReminderError):
        store.acknowledge(row["id"], "phone", first["delivery_id"], first["lease_token"])
    with pytest.raises(ReminderError):
        store.acknowledge(row["id"], "other", second["delivery_id"], second["lease_token"])
    assert store.acknowledge(row["id"], "phone", second["delivery_id"], second["lease_token"])["state"] == "delivered"


def test_simultaneous_claims_have_one_winner(store, clock):
    create(store)
    clock[0] += timedelta(minutes=2)
    start = Barrier(2)
    def claim(consumer):
        start.wait(timeout=5)
        return store.claim(consumer)["deliveries"]
    with ThreadPoolExecutor(2) as workers:
        results = list(workers.map(claim, ["phone", "laptop"]))
    assert sorted(map(len, results)) == [0, 1]


def test_concurrent_edits_have_one_winner(store):
    row = create(store)
    start = Barrier(2)
    def edit(title):
        start.wait(timeout=5)
        try:
            store.edit(row["id"], 1, title, "2026-12-01 09:00", "Asia/Dhaka")
            return 200
        except ReminderError as error:
            return error.status
    with ThreadPoolExecutor(2) as workers:
        assert sorted(workers.map(edit, ["First", "Second"])) == [200, 409]


def test_completed_or_missing_linked_commitment_suppresses_claim_and_ack(tmp_path, clock):
    active = {"task-1"}
    store = ReminderStore(tmp_path, clock=lambda: clock[0], active_commitments=lambda: active)
    first = create(store, commitment_id="task-1")
    second = create(store, commitment_id="task-1")
    clock[0] += timedelta(minutes=2)
    [a, b] = store.claim("phone")["deliveries"]
    active.clear()
    result = store.acknowledge(a["id"], "phone", a["delivery_id"], a["lease_token"])
    assert result["state"] == "cancelled"
    clock[0] += timedelta(seconds=61)
    assert store.claim("phone")["deliveries"] == []
    assert {store.read(first["id"])["state"], store.read(second["id"])["state"]} == {"cancelled"}


def test_unknown_commitment_is_not_silently_created(store):
    with pytest.raises(ReminderError, match="unfinished commitment"):
        create(store, commitment_id="missing")
    assert store.list()["reminders"] == []


def test_delivery_claims_are_bounded_and_listing_paginates(store, clock):
    for number in range(52):
        store.create(str(number), "2026-11-30 18:01", "Asia/Dhaka")
    first = store.list()
    second = store.list(first["next_offset"])
    assert len(first["reminders"]) == 50 and len(second["reminders"]) == 2
    clock[0] += timedelta(minutes=2)
    assert len(store.claim("phone")["deliveries"]) == 10


def test_next_wake_tracks_edit_cancel_lease_expiry_and_delivery(store, clock):
    assert store.next_wake() == {"wake_at": None}
    row=create(store)
    assert store.next_wake() == {"wake_at": row["due_at"]}
    edited=store.edit(row["id"],1,"Tea","2026-11-30 18:02","Asia/Dhaka")
    assert store.next_wake() == {"wake_at": edited["due_at"]}
    clock[0]+=timedelta(minutes=3)
    [claimed]=store.claim("phone")["deliveries"]
    assert store.next_wake() == {"wake_at": claimed["lease_until"]}
    store.acknowledge(row["id"],"phone",claimed["delivery_id"],claimed["lease_token"])
    assert store.next_wake() == {"wake_at": None}
    other=store.create("Secret title","2026-11-30 18:10","Asia/Dhaka")
    store.cancel(other["id"],1)
    assert store.next_wake() == {"wake_at": None}


def test_native_schedule_refresh_observes_only_committed_changes(store,monkeypatch):
    import sys
    from types import SimpleNamespace
    calls=[]
    def refresh():
        # A second connection would deadlock/fail if callback ran before commit.
        calls.append(store.list()["reminders"])
    monkeypatch.setenv("MIRU_ANDROID","1")
    monkeypatch.setitem(sys.modules,"java",SimpleNamespace(jclass=lambda name:SimpleNamespace(refreshLocalReminders=refresh)))
    row=create(store)
    assert calls[-1][0]["state"] == "scheduled"
    store.edit(row["id"],1,"New","2026-11-30 18:03","Asia/Dhaka")
    assert calls[-1][0]["revision"] == 2
    with pytest.raises(ReminderError):store.cancel(row["id"],1)
    assert len(calls)==2
    store.cancel(row["id"],2)
    assert calls[-1][0]["state"] == "cancelled"
    def fail(name):raise RuntimeError("Native consumer not running")
    monkeypatch.setitem(sys.modules,"java",SimpleNamespace(jclass=fail))
    assert create(store)["state"] == "scheduled"
