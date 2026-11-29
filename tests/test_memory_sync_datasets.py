from contextlib import contextmanager
import json
from pathlib import Path

import pytest

import auth
from memory_replica import canonical, digest
from memory_sync_adapters import ADAPTERS
from test_shared_memory_backend import bearer, shared_backend, sign_in  # noqa: F401

BASE = "/api/memory-sync"


@contextmanager
def account_context(app, account):
    with app.test_request_context("/api/core-memory", headers=bearer(account)):
        assert auth.check_request() is None
        yield


def pair(app):
    client = app.test_client()
    a, b = [sign_in(client, code) for code in auth.generate_invitation_codes(2)]
    for owner, other in ((a, b), (b, a)):
        peer = client.get(BASE + "/identity", headers=bearer(other)).json["replica_id"]
        assert client.post(BASE + "/peers", headers=bearer(owner), json={"replica_id": peer}).status_code == 200
    return client, a, b


def seed(app, account, dataset):
    with account_context(app, account):
        if dataset == "notes":
            import notes_api
            return notes_api.create_personal_note("Tea", "I prefer green tea.")["id"]
        if dataset == "archive":
            import memory
            import memory_router
            memory.write_file("projects/demo/main.md", "Green tea project notes.")
            assert memory_router.upsert_slot("project", {
                "id": "demo", "title": "Tea project", "main_file": "projects/demo/main.md",
                "status": "active", "summary": "A synthetic project", "aliases": [],
            })
            return "slot/project/demo"
        import journal
        journal._save_journal("2026-11-29", {"date": "2026-11-29", "title": "Tea day",
            "narrative": "We talked about tea.", "mood": {"label": "Calm"}, "stats": {}, "highlights": []})
        return "2026-11-29"


def content(app, account, dataset, key):
    with account_context(app, account):
        return ADAPTERS[dataset]().read().get(key, {}).get("content")


def change(app, account, dataset, key, text):
    with account_context(app, account):
        if dataset == "notes":
            import notes_api
            note = notes_api.get_personal_note(key)
            notes_api.edit_personal_note(key, note["revision"], note["title"], text)
        elif dataset == "archive":
            import memory
            memory.write_file("projects/demo/main.md", text)
        else:
            import journal
            value = journal.get_journal(key)
            value["narrative"] = text
            journal._save_journal(key, value)


def remove(app, account, dataset, key):
    with account_context(app, account):
        if dataset == "notes":
            import notes_api
            notes_api.remove_personal_note(key, notes_api.get_personal_note(key)["revision"])
        elif dataset == "archive":
            import memory_router
            assert memory_router.delete_slot("project", "demo", delete_file=True)
        else:
            import journal
            Path(journal._json_path(key)).unlink()
            Path(journal._md_path(key)).unlink()


def export(client, account, dataset):
    pages, data = [], {}
    while True:
        response = client.post(f"{BASE}/datasets/{dataset}/export", headers=bearer(account), json=data)
        assert response.status_code == 200, response.get_data(as_text=True)
        page = response.json
        pages.append(page["bundle"])
        if page["next_cursor"] is None:
            return pages
        data = {"after": page["next_cursor"], "snapshot": page["snapshot"]}


def receive(client, account, dataset, pages):
    result = None
    for page in pages:
        result = client.post(f"{BASE}/datasets/{dataset}/import", headers=bearer(account), json=page)
        assert result.status_code == 200, result.get_data(as_text=True)
    return result.json


@pytest.mark.parametrize("dataset", ADAPTERS)
def test_existing_data_readers_see_synchronized_content_and_stale_deletion_is_blocked(shared_backend, dataset):
    app = shared_backend
    client, phone, laptop = pair(app)
    key = seed(app, phone, dataset)
    packet = export(client, phone, dataset)
    assert receive(client, laptop, dataset, packet)["conflicts"] == 0
    assert content(app, laptop, dataset, key) == content(app, phone, dataset, key)
    receive(client, laptop, dataset, packet)
    receive(client, phone, dataset, export(client, laptop, dataset))
    remove(app, phone, dataset, key)
    deletion = export(client, phone, dataset)
    assert any(item["content"] is None for page in deletion for item in page["records"])
    receive(client, laptop, dataset, deletion)
    receive(client, laptop, dataset, packet)
    assert content(app, laptop, dataset, key) is None


@pytest.mark.parametrize("dataset", ADAPTERS)
def test_offline_edits_are_reviewed_and_resolution_converges(shared_backend, dataset):
    app = shared_backend
    client, phone, laptop = pair(app)
    key = seed(app, phone, dataset)
    receive(client, laptop, dataset, export(client, phone, dataset))
    receive(client, phone, dataset, export(client, laptop, dataset))
    change(app, phone, dataset, key, "Phone's correction")
    change(app, laptop, dataset, key, "Laptop's correction")
    before = content(app, laptop, dataset, key)
    assert receive(client, laptop, dataset, export(client, phone, dataset))["conflicts"] == 1
    assert content(app, laptop, dataset, key) == before
    [conflict] = client.get(f"{BASE}/datasets/{dataset}/conflicts", headers=bearer(laptop)).json["conflicts"]
    result = client.post(f"{BASE}/datasets/{dataset}/resolve", headers=bearer(laptop), json={
        "id": conflict["id"], "expected_version": conflict["expected_version"], "choice": "incoming"})
    assert result.status_code == 200
    receive(client, phone, dataset, export(client, laptop, dataset))
    assert content(app, phone, dataset, key) == content(app, laptop, dataset, key)


@pytest.mark.parametrize("dataset", ["archive", "journals"])
def test_interruption_between_twin_files_recovers_without_a_false_local_edit(shared_backend, monkeypatch, dataset):
    import memory_sync_adapters as adapters
    app = shared_backend
    client, phone, laptop = pair(app)
    key = seed(app, phone, dataset)
    packet = export(client, phone, dataset)
    atomic = adapters.atomic_text
    calls = []

    def interrupt_second(path, value):
        calls.append(path)
        if len(calls) == 2:
            raise OSError("simulated interruption between files")
        atomic(path, value)

    monkeypatch.setattr(adapters, "atomic_text", interrupt_second)
    response = client.post(f"{BASE}/datasets/{dataset}/import", headers=bearer(laptop), json=packet[0])
    assert response.status_code == 503
    monkeypatch.setattr(adapters, "atomic_text", atomic)
    assert receive(client, laptop, dataset, packet)["conflicts"] == 0
    assert content(app, laptop, dataset, key) == content(app, phone, dataset, key)


@pytest.mark.parametrize("dataset", ["archive", "journals"])
def test_owner_edit_after_interruption_is_preserved_as_a_conflict(shared_backend, monkeypatch, dataset):
    import memory_sync_adapters as adapters
    app = shared_backend
    client, phone, laptop = pair(app)
    key = seed(app, phone, dataset)
    receive(client, laptop, dataset, export(client, phone, dataset))
    change(app, phone, dataset, key, "Remote update")
    packet = export(client, phone, dataset)
    atomic = adapters.atomic_text
    calls = []

    def interrupt_second(path, value):
        calls.append(path)
        if len(calls) == 2:
            raise OSError("simulated interruption")
        atomic(path, value)

    monkeypatch.setattr(adapters, "atomic_text", interrupt_second)
    assert client.post(f"{BASE}/datasets/{dataset}/import", headers=bearer(laptop), json=packet[0]).status_code == 503
    monkeypatch.setattr(adapters, "atomic_text", atomic)
    change(app, laptop, dataset, key, "Owner edit after interruption")
    current = content(app, laptop, dataset, key)
    assert receive(client, laptop, dataset, packet)["conflicts"] == 1
    assert content(app, laptop, dataset, key) == current


def test_paging_covers_all_notes_and_detects_mid_export_change(shared_backend):
    app = shared_backend
    client, phone, laptop = pair(app)
    for _ in range(6):
        seed(app, phone, "notes")
    pages = export(client, phone, "notes")
    assert [len(page["records"]) for page in pages] == [4, 2]
    receive(client, laptop, "notes", pages)
    with account_context(app, laptop):
        assert len(ADAPTERS["notes"]().read()) == 6
    first = client.post(BASE + "/datasets/notes/export", headers=bearer(phone), json={}).json
    seed(app, phone, "notes")
    response = client.post(BASE + "/datasets/notes/export", headers=bearer(phone), json={
        "after": first["next_cursor"], "snapshot": first["snapshot"]})
    assert response.status_code == 409


def test_archive_safe_markdown_and_internal_data_exclusions(shared_backend):
    import memory
    app = shared_backend
    client, phone, laptop = pair(app)
    with account_context(app, phone):
        assert memory.write_file("self/preferences.md", "A real preference")
        assert memory.write_file("_slots/persona_writer_meta.json", '{"private_runtime": true}')
        assert memory.write_file("journal/2026-11-28.md", "Legacy unstructured journal")
        assert memory.write_file("projects/orphan/main.md", "Unregistered slot file")
    pages = export(client, phone, "archive")
    keys = [item["key"] for page in pages for item in page["records"]]
    assert keys == ["file/self/preferences.md"]
    receive(client, laptop, "archive", pages)
    with account_context(app, laptop):
        assert memory.read_file("self/preferences.md") == "A real preference"


def test_traversal_and_symbolic_links_never_write_outside_memory(shared_backend, tmp_path):
    import storage
    app = shared_backend
    client, phone, laptop = pair(app)
    with account_context(app, phone):
        outside = tmp_path / "outside.md"
        outside.write_text("Private outside content")
        root = Path(storage.get_data_dir()) / "memory" / "self"
        root.mkdir(parents=True, exist_ok=True)
        (root / "linked.md").symlink_to(outside)
    assert client.post(BASE + "/datasets/archive/export", headers=bearer(phone), json={}).status_code == 409
    peer = client.get(BASE + "/identity", headers=bearer(phone)).json["replica_id"]
    text = canonical({"text": "must not write"})
    packet = {"protocol": 1, "scope": "archival-memory", "replica_id": peer,
              "records": [{"key": "file/../../outside.md", "content": text, "clock": {peer: 1}, "sha256": digest(text)}]}
    assert client.post(BASE + "/datasets/archive/import", headers=bearer(laptop), json=packet).status_code == 400
    assert outside.read_text() == "Private outside content"


def test_revoking_shared_peer_applies_to_all_datasets(shared_backend):
    app = shared_backend
    client, phone, laptop = pair(app)
    seed(app, phone, "notes")
    page = export(client, phone, "notes")[0]
    peer = page["replica_id"]
    receive(client, laptop, "notes", [page])
    assert client.delete(BASE + "/peers/" + peer, headers=bearer(laptop)).status_code == 204
    assert client.post(BASE + "/datasets/notes/import", headers=bearer(laptop), json=page).status_code == 403


@pytest.mark.parametrize("dataset", ADAPTERS)
def test_deletion_versus_offline_edit_requires_review(shared_backend, dataset):
    app = shared_backend
    client, phone, laptop = pair(app)
    key = seed(app, phone, dataset)
    receive(client, laptop, dataset, export(client, phone, dataset))
    receive(client, phone, dataset, export(client, laptop, dataset))
    remove(app, phone, dataset, key)
    change(app, laptop, dataset, key, "Offline correction must remain")
    before = content(app, laptop, dataset, key)
    assert receive(client, laptop, dataset, export(client, phone, dataset))["conflicts"] == 1
    assert content(app, laptop, dataset, key) == before
    [entry] = client.get(f"{BASE}/datasets/{dataset}/conflicts", headers=bearer(laptop)).json["conflicts"]
    assert entry["incoming"]["content"] is None


@pytest.mark.parametrize("dataset", ["archive", "journals"])
def test_ordinary_account_request_recovers_an_interrupted_import(shared_backend, monkeypatch, dataset):
    import memory_sync_adapters as adapters
    app = shared_backend
    client, phone, laptop = pair(app)
    key = seed(app, phone, dataset)
    packet = export(client, phone, dataset)[0]
    atomic = adapters.atomic_text
    count = 0

    def interrupt_second(path, value):
        nonlocal count
        count += 1
        if count == 2:
            raise OSError("interrupted")
        atomic(path, value)

    monkeypatch.setattr(adapters, "atomic_text", interrupt_second)
    assert client.post(f"{BASE}/datasets/{dataset}/import", headers=bearer(laptop), json=packet).status_code == 503
    monkeypatch.setattr(adapters, "atomic_text", atomic)
    assert client.get("/api/core-memory", headers=bearer(laptop)).status_code == 200
    assert content(app, laptop, dataset, key) == content(app, phone, dataset, key)


def test_derived_index_failure_is_retried_before_account_readers(shared_backend, monkeypatch):
    import memory_router
    app = shared_backend
    client, phone, laptop = pair(app)
    seed(app, phone, "archive")
    packet = export(client, phone, "archive")[0]
    original = memory_router.regenerate_index_md
    monkeypatch.setattr(memory_router, "regenerate_index_md", lambda: False)
    assert client.post(BASE + "/datasets/archive/import", headers=bearer(laptop), json=packet).status_code == 503
    assert client.get("/api/core-memory", headers=bearer(laptop)).status_code == 503
    assert client.get("/api/auth/me", headers=bearer(laptop)).status_code == 200
    monkeypatch.setattr(memory_router, "regenerate_index_md", original)
    assert client.get("/api/core-memory", headers=bearer(laptop)).status_code == 200


@pytest.mark.parametrize(("dataset", "bad_key", "bad_content"), [
    ("notes", "../../auth.json", {"title": "Title", "content": "Text", "created_at": "2026-11-29T00:00:00"}),
    ("notes", "00000000-0000-0000-0000-000000000001", {"title": "Title", "content": None, "created_at": "invalid"}),
    ("archive", "slot/project/demo", {"metadata": {"id": "demo", "title": "Title", "main_file": "../../auth.json"}, "text": "Text"}),
    ("archive", "file/_slots/project.json", {"text": "Text"}),
    ("journals", "2026-11-29", {"journal": {"date": "2026-11-30", "narrative": "Wrong date"}, "markdown": "Text"}),
])
def test_malformed_dataset_records_are_rejected(shared_backend, dataset, bad_key, bad_content):
    app = shared_backend
    client, phone, laptop = pair(app)
    peer = client.get(BASE + "/identity", headers=bearer(phone)).json["replica_id"]
    value = canonical(bad_content)
    packet = {"protocol": 1, "scope": ADAPTERS[dataset].scope, "replica_id": peer,
              "records": [{"key": bad_key, "content": value, "clock": {peer: 1}, "sha256": digest(value)}]}
    assert client.post(f"{BASE}/datasets/{dataset}/import", headers=bearer(laptop), json=packet).status_code == 400
    with account_context(app, laptop):
        assert ADAPTERS[dataset]().read() == {}
