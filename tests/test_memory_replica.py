from copy import deepcopy
import sqlite3
from uuid import uuid4

import pytest

from memory_replica import MemoryReplica, SyncError, digest


class Blocks:
    def __init__(self):
        self.values = {key: {"content": "", "revision": 0, "limit": 5000}
                       for key in ("human", "persona")}

    def read(self):
        return deepcopy(self.values)

    def edit(self, key, text):
        self.values[key]["content"] = text
        self.values[key]["revision"] += 1

    def write(self, key, content, revision):
        if self.values[key]["revision"] != revision:
            return {"ok": False}
        self.edit(key, content or "")
        return {"ok": True, "revision": self.values[key]["revision"]}


@pytest.fixture
def replicas(tmp_path):
    a_blocks, b_blocks = Blocks(), Blocks()
    a = MemoryReplica(tmp_path / "phone.sqlite3", a_blocks)
    b = MemoryReplica(tmp_path / "laptop.sqlite3", b_blocks)
    a.trust(b.id)
    b.trust(a.id)
    return a, b, a_blocks, b_blocks


def test_independent_replica_memory_and_duplicate_delivery(replicas):
    phone, laptop, phone_blocks, laptop_blocks = replicas
    phone_blocks.edit("human", "Prefers green")
    packet = phone.export()
    assert laptop.receive(packet) == {"ok": True, "conflicts": 0}
    revision = laptop_blocks.read()["human"]["revision"]
    laptop.receive(packet)
    assert laptop_blocks.read()["human"]["revision"] == revision
    assert laptop_blocks.read()["human"]["content"] == "Prefers green"
    phone.receive(laptop.export())
    assert phone.export()["records"] == laptop.export()["records"]


def test_tombstone_blocks_stale_resurrection_after_restart(replicas):
    phone, laptop, phone_blocks, laptop_blocks = replicas
    phone_blocks.edit("human", "Old preference")
    stale = phone.export()
    laptop.receive(stale)
    phone.receive(laptop.export())
    phone_blocks.edit("human", "")
    cleared = phone.export()
    assert cleared["records"][0]["content"] is None
    laptop.receive(cleared)
    restarted = MemoryReplica(laptop.path, laptop_blocks)
    restarted.receive(stale)
    assert laptop_blocks.read()["human"]["content"] == ""
    assert restarted.export()["records"][0]["clock"] == cleared["records"][0]["clock"]


@pytest.mark.parametrize("choice", ["local", "incoming"])
def test_offline_conflict_review_resolution_and_convergence(replicas, choice):
    phone, laptop, phone_blocks, laptop_blocks = replicas
    phone_blocks.edit("human", "Shared baseline")
    laptop.receive(phone.export())
    phone.receive(laptop.export())
    phone_blocks.edit("human", "Phone correction")
    laptop_blocks.edit("human", "Laptop correction")
    laptop.receive(phone.export())
    laptop.receive(phone.export())
    assert laptop_blocks.read()["human"]["content"] == "Laptop correction"
    [conflict] = laptop.conflicts()
    assert conflict["incoming"]["content"] == "Phone correction"
    laptop.resolve(conflict["id"], conflict["expected_version"], choice)
    phone.receive(laptop.export())
    assert phone.export()["records"] == laptop.export()["records"]
    assert laptop_blocks.read()["human"]["content"] == ("Laptop correction" if choice == "local" else "Phone correction")
    assert laptop.conflicts() == []


def test_stale_conflict_resolution_does_not_overwrite_new_edit(replicas):
    phone, laptop, phone_blocks, laptop_blocks = replicas
    phone_blocks.edit("human", "Phone says green")
    laptop_blocks.edit("human", "Laptop says blue")
    laptop.receive(phone.export())
    [conflict] = laptop.conflicts()
    laptop_blocks.edit("human", "Owner now says red")
    with pytest.raises(SyncError, match="changed"):
        laptop.resolve(conflict["id"], conflict["expected_version"], "incoming")
    assert laptop_blocks.read()["human"]["content"] == "Owner now says red"


def test_delete_versus_offline_edit_is_a_conflict(replicas):
    phone, laptop, phone_blocks, laptop_blocks = replicas
    phone_blocks.edit("human", "Baseline")
    laptop.receive(phone.export())
    phone.receive(laptop.export())
    phone_blocks.edit("human", "")
    laptop_blocks.edit("human", "Offline correction")
    laptop.receive(phone.export())
    assert laptop_blocks.read()["human"]["content"] == "Offline correction"
    assert laptop.conflicts()[0]["incoming"]["content"] is None


def test_untrusted_or_revoked_peer_cannot_import(replicas):
    phone, laptop, phone_blocks, laptop_blocks = replicas
    laptop.untrust(phone.id)
    phone_blocks.edit("human", "Unknown source")
    with pytest.raises(SyncError) as error:
        laptop.receive(phone.export())
    assert error.value.status == 403
    assert laptop_blocks.read()["human"]["content"] == ""


@pytest.mark.parametrize("mutation", [
    lambda p: p.update(protocol=True),
    lambda p: p["records"][1].update(key="../../auth.json"),
    lambda p: p["records"][1].update(sha256="bad"),
    lambda p: p["records"].append(p["records"][0]),
    lambda p: p["records"][1].update(clock={str(uuid4()): True}),
    lambda p: p["records"][1].update(content="x" * 5001),
])
def test_invalid_packet_is_rejected_before_any_projection_write(replicas, mutation):
    phone, laptop, phone_blocks, laptop_blocks = replicas
    phone_blocks.edit("human", "Must not partially apply")
    packet = phone.export()
    mutation(packet)
    with pytest.raises(SyncError):
        laptop.receive(packet)
    assert laptop_blocks.read()["human"]["content"] == ""


def test_local_edit_between_scan_and_apply_is_preserved(replicas, monkeypatch):
    phone, laptop, phone_blocks, laptop_blocks = replicas
    phone_blocks.edit("human", "Incoming")
    apply = laptop._apply

    def raced(db, incoming, current):
        laptop_blocks.edit("human", "New local fact")
        return apply(db, incoming, current)

    monkeypatch.setattr(laptop, "_apply", raced)
    laptop.receive(phone.export())
    assert laptop_blocks.read()["human"]["content"] == "New local fact"
    assert len(laptop.conflicts()) == 1


@pytest.mark.parametrize("after_write", [False, True])
def test_apply_intent_recovers_before_or_after_projection_write(replicas, monkeypatch, after_write):
    phone, laptop, phone_blocks, laptop_blocks = replicas
    phone_blocks.edit("human", "Persist across interruption")
    original = laptop_blocks.write

    def interrupted(*args):
        if after_write:
            original(*args)
        raise OSError("simulated interruption")

    monkeypatch.setattr(laptop_blocks, "write", interrupted)
    with pytest.raises(OSError):
        laptop.receive(phone.export())
    with sqlite3.connect(laptop.path) as db:
        assert db.execute("SELECT count(*) FROM applications").fetchone()[0] == 1
    monkeypatch.setattr(laptop_blocks, "write", original)
    restarted = MemoryReplica(laptop.path, laptop_blocks)
    restarted.receive(phone.export())
    assert laptop_blocks.read()["human"]["content"] == "Persist across interruption"
    assert restarted.conflicts() == []


def test_equal_versions_with_different_content_are_rejected(replicas):
    phone, laptop, phone_blocks, laptop_blocks = replicas
    phone_blocks.edit("human", "Original")
    packet = phone.export()
    laptop.receive(packet)
    packet["records"][0].update(content="Forged same version", sha256=digest("Forged same version"))
    with pytest.raises(SyncError, match="Equal versions"):
        laptop.receive(packet)
    assert laptop_blocks.read()["human"]["content"] == "Original"


def test_same_content_concurrent_edits_merge_without_conflict(replicas):
    phone, laptop, phone_blocks, laptop_blocks = replicas
    phone_blocks.edit("human", "Agreed fact")
    laptop_blocks.edit("human", "Agreed fact")
    laptop.receive(phone.export())
    phone.receive(laptop.export())
    assert laptop.conflicts() == []
    assert laptop.export()["records"] == phone.export()["records"]


def test_resolving_one_conflict_preserves_other_unreviewed_candidates(replicas, tmp_path):
    phone, laptop, phone_blocks, laptop_blocks = replicas
    extra_blocks = Blocks()
    extra = MemoryReplica(tmp_path / "third.sqlite3", extra_blocks)
    laptop.trust(extra.id)
    phone_blocks.edit("human", "Phone fact")
    laptop_blocks.edit("human", "Laptop fact")
    extra_blocks.edit("human", "Third fact")
    laptop.receive(phone.export())
    laptop.receive(extra.export())
    conflicts = laptop.conflicts()
    assert len(conflicts) == 2
    selected = next(item for item in conflicts if item["incoming"]["content"] == "Phone fact")
    laptop.resolve(selected["id"], selected["expected_version"], "incoming")
    [remaining] = laptop.conflicts()
    assert remaining["incoming"]["content"] == "Third fact"
    assert remaining["local"]["content"] == "Phone fact"


def test_forged_future_local_clock_is_rejected(replicas):
    phone, laptop, phone_blocks, laptop_blocks = replicas
    phone_blocks.edit("human", "Incoming")
    bundle = phone.export()
    bundle["records"][0]["clock"][laptop.id] = 99
    with pytest.raises(SyncError, match="unknown local version"):
        laptop.receive(bundle)
    assert laptop_blocks.read()["human"]["content"] == ""


def test_core_scope_does_not_expand_to_unrelated_legacy_blocks(replicas):
    phone, laptop, phone_blocks, laptop_blocks = replicas
    phone_blocks.values["unrelated"] = {"content": "Outside the core sync scope", "revision": 1, "limit": 5000}
    assert [item["key"] for item in phone.export()["records"]] == ["human", "persona"]
