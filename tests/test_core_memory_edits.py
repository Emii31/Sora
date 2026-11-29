"""Durable account memory edits and stale background generation protection."""
import json

import pytest


@pytest.fixture
def memory_file(monkeypatch, tmp_path):
    import core_memory
    path = tmp_path / "core_memory.json"
    monkeypatch.setattr(core_memory, "_core_memory_path", lambda: str(path))
    return path


def test_legacy_revision_edit_clear_and_restart(memory_file):
    import core_memory as cm
    memory_file.write_text(json.dumps({
        "human": {"value": "Likes blue", "limit": 5000},
        "persona": {"value": "We enjoyed tea together", "limit": 5000},
    }))
    assert cm.get_snapshot()["human"]["revision"] == 0
    assert cm.set_block("human", "Likes green", 0)["revision"] == 1
    assert cm.set_block("human", "old reply", 0)["status"] == 409
    assert cm.set_block("human", "", 1)["revision"] == 2
    cm.initialize_from_existing()
    assert cm.get_block("human") == ""
    assert cm.get_block("persona") == "We enjoyed tea together"
    # Read from disk in a fresh process, rather than relying on a module cache.
    import subprocess
    import sys
    output = subprocess.check_output([sys.executable, "-c",
        "import core_memory as c; c.CORE_MEMORY_PATH = " + repr(str(memory_file)) +
        "; assert c.get_block('human') == ''; "
        "assert c.get_block('persona') == 'We enjoyed tea together'; print('persisted')"], text=True)
    assert output.strip() == "persisted"


@pytest.mark.parametrize("revision", [None, True, -1, "0", 0.0])
def test_invalid_revision_is_rejected(memory_file, revision):
    import core_memory as cm
    assert cm.set_block("human", "New fact", revision)["status"] == 400
    assert not memory_file.exists()


def test_explicit_edit_invalidates_stale_background_append_and_replace(memory_file):
    import core_memory as cm
    cm.append("human", "Likes blue", auto_consolidate=False)
    revision = cm.get_snapshot()["human"]["revision"]
    cm.set_block("human", "Likes green", revision)
    assert not cm.append("human", "Likes blue", expected_revision=revision)["ok"]
    assert not cm.replace("human", "Likes", "Hates", expected_revision=revision)["ok"]
    assert cm.get_block("human") == "Likes green"
    # Even an edit to the same content expresses an owner decision.
    current = cm.get_snapshot()["human"]["revision"]
    assert cm.set_block("human", "Likes green", current)["revision"] == current + 1


def test_consolidation_cannot_overwrite_a_concurrent_correction(memory_file, monkeypatch):
    import core_memory as cm
    import prompt
    cm.append("human", "x" * 4500, auto_consolidate=False)

    def slow_model(*args, **kwargs):
        revision = cm.get_snapshot()["human"]["revision"]
        cm.set_block("human", "Owner corrected this", revision)
        return "Outdated compressed version"

    monkeypatch.setattr(prompt, "_call_llm_text", slow_model)
    assert not cm.consolidate("human")["ok"]
    assert cm.get_block("human") == "Owner corrected this"


def test_failed_atomic_save_preserves_previous_file(memory_file, monkeypatch):
    import core_memory as cm
    cm.set_block("human", "Keep this", 0)
    before = memory_file.read_bytes()

    def failed_rename(*args):
        raise OSError("simulated disk error")

    monkeypatch.setattr(cm.os, "replace", failed_rename)
    with pytest.raises(OSError):
        cm.set_block("human", "Incomplete replacement", 1)
    assert memory_file.read_bytes() == before
    assert list(memory_file.parent.glob(".core-memory-*")) == []


def test_real_persona_worker_rejects_generation_after_owner_correction(memory_file, monkeypatch):
    import core_memory as cm
    import identity
    import memory_prompts_v3
    import persona_writer_state as pws
    import sleep_agent
    from types import SimpleNamespace

    class ImmediateThread:
        def __init__(self, target, **kwargs):
            self.target = target

        def start(self):
            self.target()

    monkeypatch.setattr(sleep_agent.threading, "Thread", ImmediateThread)
    monkeypatch.setattr(identity, "get_user_name", lambda: "Test owner")
    monkeypatch.setattr(identity, "compose_ground_truth_block", lambda: "")
    monkeypatch.setattr(pws, "load_meta", pws._empty_meta)
    monkeypatch.setattr(pws, "reset_after_run", lambda **kwargs: None)

    def generated_update(**kwargs):
        assert kwargs["current_human"] == ""
        cm.set_block("human", "Owner says green", 0)
        return SimpleNamespace(human_update=SimpleNamespace(
            action="append", content="Old claim: blue"), persona_update=None)

    monkeypatch.setattr(memory_prompts_v3, "call_persona_writer", generated_update)
    sleep_agent.SleepAgent(user_id="_admin")._trigger_persona_writer_async()
    assert cm.get_block("human") == "Owner says green"


@pytest.mark.parametrize("failure", [False, True])
def test_persona_worker_preserves_new_arrivals_or_failed_work(memory_file, monkeypatch, failure):
    import identity
    import memory_prompts_v3
    import persona_writer_state as pws
    import sleep_agent
    from types import SimpleNamespace

    monkeypatch.setattr(pws, "_meta_path", lambda: str(memory_file.parent / "persona.json"))
    monkeypatch.setattr(identity, "get_user_name", lambda: "Owner")
    monkeypatch.setattr(identity, "compose_ground_truth_block", lambda: "")
    pws.record_batch([{"role": "user", "text": "First batch"}], [])
    started = []

    class HeldThread:
        def __init__(self, target, **kwargs):
            self.target = target

        def start(self):
            started.append(self.target)

    monkeypatch.setattr(sleep_agent.threading, "Thread", HeldThread)

    def model(**kwargs):
        pws.record_batch([{"role": "user", "text": "Arrived during generation"}], [])
        return None if failure else SimpleNamespace(human_update=None, persona_update=None)

    monkeypatch.setattr(memory_prompts_v3, "call_persona_writer", model)
    agent = sleep_agent.SleepAgent(user_id="_admin")
    agent._trigger_persona_writer_async()
    agent._trigger_persona_writer_async()
    assert len(started) == 1
    started[0]()
    assert not agent._persona_running
    saved = pws.load_meta()
    assert saved["batches_since_last_run"] == (2 if failure else 1)
    assert saved["pending_batch_dialogs"][-1][0]["text"] == "Arrived during generation"
    if failure:
        assert saved["failure_count"] == 1 and saved["retry_after"]
