"""Qualify a reviewed note-writing skill through real disposable HTTP processes and CLI."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from uuid import uuid4

from qualify_memory_sync import Backend, ROOT


def qualify():
    with tempfile.TemporaryDirectory(prefix="sora-note-skill-") as directory:
        backend = Backend(Path(directory) / "owner")
        try:
            backend.start()
            def cli(*args, text=None, expected=0):
                result = subprocess.run([sys.executable, "-m", "scripts.manage_skills", "--config", str(backend.config),
                    "--port", str(backend.port), *args], input=text, cwd=ROOT,
                    capture_output=True, text=True, timeout=20)
                if result.returncode != expected:
                    raise RuntimeError("Note-skill owner CLI returned an unexpected result")
                return json.loads(result.stdout) if expected == 0 else None
            row = cli("propose", "packing-note", "--name", "Save packing note", "--description", "Save my supplied packing list",
                      "--heading", "Packing", "--save-note-title", "Trip checklist")
            version, digest = str(row["version"]), row["digest"]
            assert cli("preview", "packing-note", version)["side_effects"] == ["personal_note.create"]
            assert backend.request("GET", "/api/notes")["notes"] == []
            invocation = str(uuid4())
            args = ("run", "packing-note", version, digest, "--request-id", invocation)
            text = "Tea\nCharger\n"
            cli(*args, text=text, expected=1)
            cli("approve", "packing-note", version, digest, "--confirm")
            first = cli(*args, text=text)
            assert first["outcome"] == "created"
            identity = first["note_id"]
            backend.stop()
            backend.start()
            repeat = cli(*args, text=text)
            assert repeat["note_id"] == identity and repeat["replayed"] is True
            assert len(backend.request("GET", "/api/notes")["notes"]) == 1
            backend.request("PUT", "/api/notes/" + identity, {"title": "Edited by owner", "content": "Keep this edit", "revision": 1})
            assert cli(*args, text=text)["note"]["content"] == "Keep this edit"
            cli("disable", "packing-note", "--revision", "0", "--confirm")
            cli(*args, text=text, expected=1)
            cli("restore", "packing-note", version, digest, "--revision", "1", "--confirm")
            backend.request("DELETE", "/api/notes/" + identity + "?revision=2")
            assert cli(*args, text=text)["outcome"] == "note_deleted"
            assert backend.request("GET", "/api/notes")["notes"] == []
            return {"ok": True, "real_http_and_owner_cli": True, "pending_has_no_note_write": True,
                    "approved_skill_saves_note": True, "retry_after_process_restart_has_no_duplicate": True,
                    "owner_edit_preserved": True, "disablement_blocks_replay": True,
                    "restored_version_does_not_resurrect_deleted_note": True, "production_data_touched": False}
        finally:
            backend.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    text = json.dumps(qualify(), indent=2) + "\n"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
