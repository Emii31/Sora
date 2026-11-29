"""Exercise notes, archival slots and journal sync through disposable HTTP processes."""
import argparse
import json
from pathlib import Path
import tempfile

from qualify_memory_sync import Backend


def qualify():
    with tempfile.TemporaryDirectory(prefix="sora-dataset-http-") as temporary:
        root = Path(temporary)
        phone = Backend(root / "phone", seed_datasets=True)
        laptop = Backend(root / "laptop")
        try:
            phone.start()
            laptop.start()
            phone_id = json.loads(phone.cli("identity"))["replica_id"]
            laptop_id = json.loads(laptop.cli("identity"))["replica_id"]
            phone.cli("trust", laptop_id)
            laptop.cli("trust", phone_id)
            exports = {}
            for dataset in ("notes", "archive", "journals"):
                path = root / (dataset + ".json")
                phone.cli("--dataset", dataset, "export", "--out", str(path))
                assert path.stat().st_mode & 0o777 == 0o600
                package = json.loads(path.read_text())
                assert all(page["replica_id"] == phone_id for page in package["bundles"])
                laptop.cli("--dataset", dataset, "import", "--file", str(path))
                exports[dataset] = path
            assert len(json.loads(exports["notes"].read_text())["bundles"]) == 2
            notes = laptop.request("GET", "/api/notes")["notes"]
            assert len(notes) == 6
            slot = laptop.request("GET", "/api/memory/slot/project/qualify")
            assert slot["main_md"] == "Synthetic archival project"
            journal = laptop.request("GET", "/api/journal/2026-11-29")
            assert "A synthetic day with tea." in json.dumps(journal)
            markdown = laptop.request("GET", "/api/memory/read?path=journal/2026-11-29.md")
            assert "A synthetic day with tea." in markdown["content"]

            note_id = notes[0]["id"]
            original = phone.request("GET", "/api/notes/" + note_id)
            phone.request("PUT", "/api/notes/" + note_id, {
                "revision": original["revision"], "title": original["title"], "content": "Synthetic phone correction"})
            local = laptop.request("GET", "/api/notes/" + note_id)
            laptop.request("PUT", "/api/notes/" + note_id, {
                "revision": local["revision"], "title": local["title"], "content": "Synthetic laptop correction"})
            changed = root / "changed-notes.json"
            phone.cli("--dataset", "notes", "export", "--out", str(changed))
            laptop.cli("--dataset", "notes", "import", "--file", str(changed))
            review = root / "review.json"
            laptop.cli("--dataset", "notes", "conflicts", "--out", str(review))
            [conflict] = json.loads(review.read_text())["conflicts"]
            laptop.cli("--dataset", "notes", "resolve", "--id", conflict["id"],
                       "--expected-version", conflict["expected_version"], "--choice", "incoming")
            assert laptop.request("GET", "/api/notes/" + note_id)["content"] == "Synthetic phone correction"

            # Restart preserves imported storage and replica versions.
            laptop.stop()
            laptop.start()
            assert json.loads(laptop.cli("identity"))["replica_id"] == laptop_id
            assert laptop.request("GET", "/api/memory/slot/project/qualify")["main_md"] == "Synthetic archival project"
            # Remove one source note and prove old packages cannot bring it back.
            resolved = root / "resolved-notes.json"
            laptop.cli("--dataset", "notes", "export", "--out", str(resolved))
            phone.cli("--dataset", "notes", "import", "--file", str(resolved))
            source_note = phone.request("GET", "/api/notes/" + note_id)
            phone.request("DELETE", f"/api/notes/{note_id}?revision={source_note['revision']}")
            deleted = root / "deleted-notes.json"
            phone.cli("--dataset", "notes", "export", "--out", str(deleted))
            laptop.cli("--dataset", "notes", "import", "--file", str(deleted))
            laptop.cli("--dataset", "notes", "import", "--file", str(exports["notes"]))
            assert len(laptop.request("GET", "/api/notes")["notes"]) == 5
            return {"ok": True, "datasets": ["notes", "archive", "journals"],
                    "separate_processes": True, "real_http_and_cli": True,
                    "paged_export": True, "shared_peer_identity": True,
                    "existing_data_readers": True, "journal_markdown_twin": True,
                    "note_conflict_resolution": True, "restart_persistence": True,
                    "note_deletion_and_stale_replay": True,
                    "production_data_touched": False, "android_deployment_tested": False}
        finally:
            phone.stop()
            laptop.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = qualify()
    text = json.dumps(result, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
