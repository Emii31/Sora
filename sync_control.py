"""Bounded foreground sync attempts and private, content-free status snapshots."""
from contextlib import contextmanager
from datetime import datetime, timezone
import fcntl
import json
import math
import os
from pathlib import Path
import stat
import tempfile
import time

from replica_transport import SCOPES, TransportError


def _private_regular(details):
    if (not stat.S_ISREG(details.st_mode) or details.st_uid != os.getuid()
            or stat.S_IMODE(details.st_mode) & 0o077):
        raise ValueError("Sync control files must be private regular files")


class SyncControl:
    def __init__(self, profile):
        self.profile = Path(profile).resolve()
        self.path = Path(str(self.profile) + ".sync-status.json")
        self.lock_path = Path(str(self.profile) + ".sync.lock")

    @contextmanager
    def locked(self):
        descriptor = os.open(self.lock_path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
        try:
            _private_regular(os.fstat(descriptor))
            try:
                fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise ValueError("Another sync is using this profile") from None
            yield
        finally:
            os.close(descriptor)

    def read(self):
        descriptor = os.open(self.path, os.O_RDONLY | os.O_NOFOLLOW)
        with os.fdopen(descriptor, "rb") as stream:
            _private_regular(os.fstat(stream.fileno()))
            data = stream.read(8193)
        if len(data) > 8192:
            raise ValueError("Invalid sync status")
        return json.loads(data)

    def write(self, value):
        if self.path.exists() or self.path.is_symlink():
            _private_regular(self.path.lstat())
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=self.path.parent, prefix=".sora-sync-", delete=False) as stream:
                temporary = stream.name
                stream.write(json.dumps(value, sort_keys=True).encode("utf-8"))
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, self.path)
            temporary = None
            descriptor = os.open(self.path.parent, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(descriptor)
            finally:
                os.close(descriptor)
        finally:
            if temporary is not None:
                os.unlink(temporary)


def run_sync(operation, control, *, attempts=1, retry_delay=2, sleep=time.sleep):
    """Retry only explicitly classified temporary failures; never issue credentials."""
    if type(attempts) is not int or not 1 <= attempts <= 5:
        raise ValueError("Use one to five attempts")
    if not isinstance(retry_delay, (int, float)) or not math.isfinite(retry_delay) or not 0 <= retry_delay <= 10:
        raise ValueError("Use a retry delay between zero and ten seconds")
    with control.locked():
        attempt = 0
        last_state = None

        def status(state, **extra):
            nonlocal last_state
            control.write({"version": 1, "state": state, "attempt": attempt, "max_attempts": attempts,
                           "recorded_at": datetime.now(timezone.utc).isoformat(), **extra})
            last_state = state

        try:
            for attempt in range(1, attempts + 1):
                status("running")
                try:
                    result = operation()
                except TransportError as error:
                    if not error.retryable or attempt == attempts:
                        status("unavailable" if error.retryable else "stopped")
                        raise
                    status("retrying", retry_in_seconds=retry_delay)
                    sleep(retry_delay)
                    continue
                counts = result["datasets"]
                if (not isinstance(counts, dict) or not counts or any(name not in SCOPES for name in counts)
                        or any(not isinstance(value, dict) or set(value) != {"local_conflicts", "remote_conflicts"}
                               or any(type(count) is not int or count < 0 for count in value.values())
                               for value in counts.values())):
                    raise ValueError("Invalid conflict summary")
                conflicts = any(value["local_conflicts"] or value["remote_conflicts"] for value in counts.values())
                status("needs_review" if conflicts else "succeeded", datasets=counts)
                return result
        except KeyboardInterrupt:
            status("cancelled")
            raise
        except Exception:
            # Never copy exception text, credentials, URLs or memory into status.
            # Preserve the more specific exhausted-network state.
            if last_state not in {"unavailable", "stopped"}:
                status("stopped")
            raise
