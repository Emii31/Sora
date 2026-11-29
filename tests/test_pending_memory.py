"""Pending chat survives backend restarts without crossing account boundaries."""
import subprocess
import sys

import pytest

from pending_memory import PendingMemory
from sleep_agent import SleepAgent


@pytest.fixture
def agent(tmp_path, monkeypatch):
    monkeypatch.setattr(SleepAgent, "_reset_timer", lambda self: None)
    instance = SleepAgent(user_id="memory-owner", user_data_dir=str(tmp_path))
    # This fixture tests delivery; account-context routing has separate API tests.
    monkeypatch.setattr(instance, "_push_user_context", lambda: None)
    instance._user_data_dir = None
    return instance


def test_crash_recovery_in_fresh_process(tmp_path):
    path = str(tmp_path / "pending.sqlite3")
    subprocess.check_call([sys.executable, "-c", "\n".join([
        "from pending_memory import PendingMemory",
        "import os",
        f"q = PendingMemory({path!r})",
        "q.enqueue({'role': 'user', 'text': 'I prefer green', 'time': '2026-11-29'})",
        "assert len(q.claim(12)) == 1",
        "os._exit(0)",
    ])])
    queue = PendingMemory(path)
    batch = queue.claim(12)
    assert batch[0][1]["text"] == "I prefer green"
    queue.acknowledge([batch[0][0]])
    assert PendingMemory(path).count() == 0


def test_sleep_agent_acknowledges_only_success(agent, monkeypatch):
    agent.enqueue("user", "Remember green", "2026-11-29")
    observed = []

    def fail(batch):
        raise RuntimeError("provider offline")

    monkeypatch.setattr(agent, "_process_batch", fail)
    agent.flush_sync()
    assert agent.pending_count() == 1
    monkeypatch.setattr(agent, "_process_batch", lambda batch: observed.extend(batch))
    agent.flush_sync()
    assert agent.pending_count() == 0
    assert observed == [{"role": "user", "text": "Remember green", "time": "2026-11-29"}]


def test_restart_restores_unflushed_entries_and_isolates_accounts(tmp_path, monkeypatch):
    monkeypatch.setattr(SleepAgent, "_reset_timer", lambda self: None)
    first = SleepAgent(user_id="first", user_data_dir=str(tmp_path / "first"))
    first.enqueue("user", "Account one only")
    second = SleepAgent(user_id="second", user_data_dir=str(tmp_path / "second"))
    assert second.pending_count() == 0
    resumed = SleepAgent(user_id="first", user_data_dir=str(tmp_path / "first"))
    assert resumed.pending_count() == 1
    assert resumed._store().claim(12)[0][1]["text"] == "Account one only"


def test_enqueue_during_processing_is_not_acknowledged_with_current_batch(agent, monkeypatch):
    agent.enqueue("user", "First")

    def process(batch):
        agent.enqueue("assistant", "Second")

    monkeypatch.setattr(agent, "_process_batch", process)
    agent.flush_sync()
    assert agent.pending_count() == 1
    assert agent._store().claim(12)[0][1]["text"] == "Second"


def test_bounded_retries_keep_failed_work_after_restart(agent, monkeypatch):
    agent.enqueue("user", "Do not silently lose this")
    monkeypatch.setattr(agent, "_process_batch", lambda batch: (_ for _ in ()).throw(RuntimeError("offline")))
    for _ in range(6):
        agent.flush_sync()
    assert agent.pending_count() == 0
    assert agent._store().failed_count() == 1
    assert PendingMemory(agent._queue_path).failed_count() == 1


def test_persona_batch_save_failure_is_not_success(monkeypatch):
    import persona_writer_state as state
    monkeypatch.setattr(state, "load_meta", state._empty_meta)
    monkeypatch.setattr(state, "save_meta", lambda meta: False)
    with pytest.raises(OSError):
        state.record_batch([{"role": "user", "text": "Green"}], [])


def test_unavailable_user_context_never_processes_into_admin(tmp_path, monkeypatch):
    monkeypatch.setattr(SleepAgent, "_reset_timer", lambda self: None)
    agent = SleepAgent(user_id="first", user_data_dir=str(tmp_path))
    agent.enqueue("user", "Private fact")
    monkeypatch.setattr(agent, "_push_user_context", lambda: None)
    monkeypatch.setattr(agent, "_process_batch", lambda batch: pytest.fail("must not process without account context"))
    agent.flush_sync()
    assert agent.pending_count() == 1


def test_slot_writer_failure_keeps_batch_for_retry(agent, monkeypatch, tmp_path):
    import identity
    import memory
    import memory_prompts_v3
    import memory_router
    monkeypatch.setattr(memory, "_memory_dir", lambda: str(tmp_path / "memory"))
    monkeypatch.setattr(memory, "read_file", lambda path: "")
    monkeypatch.setattr(identity, "get_user_name", lambda: "Owner")
    monkeypatch.setattr(identity, "compose_ground_truth_block", lambda: "")
    monkeypatch.setattr(memory_router, "load_active_slots", lambda domain: [])
    monkeypatch.setattr(memory_prompts_v3, "call_slot_writer", lambda **kwargs: None)
    agent.enqueue("user", "Please remember this")
    agent.flush_sync()
    assert agent.pending_count() == 1


def test_stopped_agent_retains_pending_without_processing(agent, monkeypatch):
    agent.enqueue("user", "Keep until next sign-in")
    agent.stop()
    monkeypatch.setattr(agent, "_process_batch", lambda batch: pytest.fail("stopped agent ran"))
    agent.flush_sync()
    assert agent.pending_count() == 1
