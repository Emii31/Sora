"""Typed account-local projections for notes, slots/Markdown and journal twins."""
from contextlib import contextmanager
from datetime import date, datetime
import json
import os
from pathlib import Path, PurePosixPath
import re
import tempfile
from uuid import UUID

import storage
from memory_replica import SyncError, canonical, digest

MAX_CHARS = 65536
ROOTS = {"people", "projects", "topics", "self", "patterns", "commitments"}
DOMAINS = {"person": "people", "project": "projects", "topic": "topics", "self": "self"}


def decode(content):
    try:
        value = json.loads(content)
    except (ValueError, TypeError, RecursionError):
        raise SyncError("Invalid structured memory content") from None
    if not isinstance(value, dict):
        raise SyncError("Structured memory must be an object")
    return value


def snapshot(content):
    return {"content": content, "revision": "sha256:" + digest(content)}


def safe_path(relative):
    """Reject traversal and symlinks, including a linked memory root."""
    root = Path(storage.get_data_dir()) / "memory"
    path = PurePosixPath(relative)
    if (not relative or path.is_absolute() or str(path) != relative or "\\" in relative
            or any(part in {".", ".."} or part.startswith(".") for part in path.parts)):
        raise SyncError("Invalid memory path")
    current = root
    for part in (None, *path.parts):
        if part is not None:
            current = current / part
        if current.is_symlink():
            raise SyncError("Linked memory paths cannot be synchronized", 409)
    return current


def read_text(path, max_bytes=MAX_CHARS * 4):
    if not path.exists():
        return None
    if not path.is_file() or path.stat().st_size > max_bytes:
        raise SyncError("Memory file is unsupported or exceeds the record limit", 413)
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeError:
        raise SyncError("A local memory file is not valid UTF-8; repair it before synchronizing", 409) from None


def atomic_text(path, content):
    if content is None:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".sora-memory-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def compatible(actual, previous, incoming):
    return all(actual[key] == previous.get(key) or actual[key] == incoming.get(key) for key in actual)


class Notes:
    scope = "personal-notes"
    max_chars = MAX_CHARS

    def valid_key(self, key):
        try:
            return isinstance(key, str) and str(UUID(key)) == key
        except ValueError:
            return False

    def validate_content(self, key, content):
        value = decode(content)
        if set(value) != {"title", "content", "created_at"}:
            raise SyncError("Invalid personal note fields")
        title, text, created = value["title"], value["content"], value["created_at"]
        if (not isinstance(title, str) or not 1 <= len(title) <= 120 or not title.isprintable()
                or not isinstance(text, str) or not text.strip() or len(text) > 10000
                or not isinstance(created, str) or len(created) > 64):
            raise SyncError("Invalid personal note")
        try:
            datetime.fromisoformat(created)
        except ValueError:
            raise SyncError("Invalid note creation time") from None

    def read(self):
        from notes_api import _notes_db
        with _notes_db() as db:
            return {row["id"]: {"content": canonical({key: row[key] for key in ("title", "content", "created_at")}),
                                "revision": row["revision"]}
                    for row in db.execute("SELECT * FROM notes")}

    def resume(self, key, content, revision, previous):
        from notes_api import _notes_db
        with _notes_db() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM notes WHERE id=?", (key,)).fetchone()
            current_revision = row["revision"] if row else 0
            if current_revision != revision:
                return {"ok": False}
            if content is None:
                db.execute("DELETE FROM notes WHERE id=?", (key,))
                return {"ok": True, "revision": 0}
            value = decode(content)
            new_revision = current_revision + 1
            if row:
                db.execute("UPDATE notes SET title=?, content=?, created_at=?, revision=? WHERE id=?",
                           (value["title"], value["content"], value["created_at"], new_revision, key))
            else:
                db.execute("INSERT INTO notes VALUES (?, ?, ?, ?, ?)",
                           (key, value["title"], value["content"], value["created_at"], new_revision))
            return {"ok": True, "revision": new_revision}


class Archive:
    scope = "archival-memory"
    max_chars = MAX_CHARS

    def valid_key(self, key):
        if not isinstance(key, str) or len(key) > 512:
            return False
        if key.startswith("slot/"):
            parts = key.split("/")
            return (len(parts) == 3 and parts[1] in DOMAINS
                    and re.fullmatch(r"[A-Za-z0-9_-]{1,120}", parts[2]) is not None)
        if key.startswith("file/"):
            relative = key[5:]
            path = PurePosixPath(relative)
            return (str(path) == relative and "\\" not in relative and not path.is_absolute()
                    and len(path.parts) >= 2 and path.parts[0] in ROOTS
                    and all(not part.startswith(".") for part in path.parts)
                    and path.suffix == ".md" and path.name != "main.md")
        return False

    def _slot(self, key):
        _, domain, identifier = key.split("/")
        return domain, identifier, f"{DOMAINS[domain]}/{identifier}/main.md"

    def validate_content(self, key, content):
        value = decode(content)
        if key.startswith("file/"):
            if set(value) != {"text"} or not isinstance(value["text"], str):
                raise SyncError("Invalid Markdown memory record")
            return
        domain, identifier, relative = self._slot(key)
        metadata = value.get("metadata")
        if (set(value) != {"metadata", "text"} or not isinstance(metadata, dict)
                or metadata.get("id") != identifier or metadata.get("main_file") != relative
                or not isinstance(metadata.get("title"), str)
                or not isinstance(metadata.get("status", "active"), str)
                or metadata.get("status", "active") not in {"active", "paused", "archived"}
                or not isinstance(value["text"], (str, type(None)))):
            raise SyncError("Invalid slot record or noncanonical slot file path")
        for field in ("icon", "summary", "created_at", "last_active"):
            if field in metadata and not isinstance(metadata[field], str):
                raise SyncError("Invalid slot metadata field")
        if ("aliases" in metadata and (not isinstance(metadata["aliases"], list)
                or any(not isinstance(alias, str) for alias in metadata["aliases"]))):
            raise SyncError("Invalid slot aliases")
        if "pinned" in metadata and type(metadata["pinned"]) is not bool:
            raise SyncError("Invalid slot pinned state")

    @contextmanager
    def locked(self):
        import memory
        import memory_router
        with memory_router._slot_write_lock, memory._write_lock:
            yield

    def _table(self, domain):
        text = read_text(safe_path(f"_slots/{domain}.json"), max_bytes=16 * 1024 * 1024)
        if text is None:
            return []
        value = decode(text)
        slots = value.get("slots")
        if not isinstance(slots, list) or any(not isinstance(slot, dict) for slot in slots):
            raise SyncError("Invalid local slot catalog; repair it before synchronizing", 409)
        ids = [slot.get("id") for slot in slots]
        if any(not isinstance(item, str) for item in ids) or len(set(ids)) != len(ids):
            raise SyncError("Invalid or duplicate local slot IDs", 409)
        return slots

    def _parts(self, key):
        if key.startswith("file/"):
            return {"text": read_text(safe_path(key[5:]))}
        domain, identifier, relative = self._slot(key)
        metadata = next((slot for slot in self._table(domain) if slot["id"] == identifier), None)
        return {"metadata": metadata, "text": read_text(safe_path(relative))}

    def read(self):
        with self.locked():
            result = {}
            for domain in DOMAINS:
                for metadata in self._table(domain):
                    key = f"slot/{domain}/{metadata['id']}"
                    if not self.valid_key(key):
                        raise SyncError("Local slot ID cannot be synchronized", 409)
                    value = self._parts(key)
                    content = canonical(value)
                    self.validate_content(key, content)
                    result[key] = snapshot(content)
            for folder in sorted(ROOTS):
                directory = safe_path(folder)
                if not directory.exists():
                    continue
                for parent, directories, filenames in os.walk(directory, followlinks=False):
                    if any((Path(parent) / item).is_symlink() for item in directories):
                        raise SyncError("Linked memory directories cannot be synchronized", 409)
                    for filename in filenames:
                        relative = (Path(parent) / filename).relative_to(Path(storage.get_data_dir()) / "memory").as_posix()
                        key = "file/" + relative
                        if self.valid_key(key):
                            result[key] = snapshot(canonical(self._parts(key)))
            return result

    def applied(self, key, content):
        with self.locked():
            actual = self._parts(key)
            target = decode(content) if content is not None else {field: None for field in actual}
            return actual == target

    def resume(self, key, content, revision, previous):
        with self.locked():
            actual = self._parts(key)
            before = decode(previous) if previous is not None else {field: None for field in actual}
            target = decode(content) if content is not None else {field: None for field in actual}
            if not compatible(actual, before, target):
                return {"ok": False}
            if key.startswith("file/"):
                atomic_text(safe_path(key[5:]), target["text"])
            else:
                domain, identifier, relative = self._slot(key)
                atomic_text(safe_path(relative), target["text"])
                slots = [slot for slot in self._table(domain) if slot["id"] != identifier]
                if target["metadata"] is not None:
                    slots.append(target["metadata"])
                atomic_text(safe_path(f"_slots/{domain}.json"), canonical({"version": 1, "slots": slots}))
            return {"ok": True, "revision": snapshot(content)["revision"] if content is not None else 0}


class Journals:
    scope = "journals"
    max_chars = MAX_CHARS

    def valid_key(self, key):
        try:
            return isinstance(key, str) and date.fromisoformat(key).isoformat() == key
        except ValueError:
            return False

    def validate_content(self, key, content):
        value = decode(content)
        journal = value.get("journal")
        if (set(value) != {"journal", "markdown"} or not isinstance(journal, dict)
                or journal.get("date") != key or not isinstance(journal.get("narrative"), str)
                or not isinstance(journal.get("title", ""), str)
                or not isinstance(journal.get("mood", {}), dict)
                or not isinstance(journal.get("stats", {}), dict)
                or not isinstance(journal.get("highlights", []), list)
                or not isinstance(value["markdown"], (str, type(None)))):
            raise SyncError("Invalid journal record")

    @contextmanager
    def locked(self):
        import journal
        import memory
        with journal._journal_lock, memory._write_lock:
            yield

    def _parts(self, key):
        text = read_text(safe_path(f"journal/{key}.json"))
        return {"journal": decode(text) if text is not None else None,
                "markdown": read_text(safe_path(f"journal/{key}.md"))}

    def read(self):
        with self.locked():
            directory = safe_path("journal")
            result = {}
            if directory.exists():
                for path in sorted(directory.glob("*.json")):
                    if not self.valid_key(path.stem):
                        raise SyncError("Invalid local journal date", 409)
                    content = canonical(self._parts(path.stem))
                    self.validate_content(path.stem, content)
                    result[path.stem] = snapshot(content)
            return result

    def applied(self, key, content):
        with self.locked():
            return self._parts(key) == (decode(content) if content is not None else {"journal": None, "markdown": None})

    def resume(self, key, content, revision, previous):
        with self.locked():
            actual = self._parts(key)
            before = decode(previous) if previous is not None else {"journal": None, "markdown": None}
            target = decode(content) if content is not None else {"journal": None, "markdown": None}
            if not compatible(actual, before, target):
                return {"ok": False}
            primary = canonical(target["journal"]) if target["journal"] is not None else None
            atomic_text(safe_path(f"journal/{key}.json"), primary)
            atomic_text(safe_path(f"journal/{key}.md"), target["markdown"])
            return {"ok": True, "revision": snapshot(content)["revision"] if content is not None else 0}


ADAPTERS = {"notes": Notes, "archive": Archive, "journals": Journals}
