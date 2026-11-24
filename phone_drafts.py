"""Short-lived review drafts for the private pairing server process."""

from threading import Lock
import time
from uuid import uuid4

import device_pairing

DRAFT_LIFETIME_SECONDS = 300
MAX_PENDING_PER_PHONE = 10
MAX_PENDING_TOTAL = 200
_lock = Lock()
_pending = {}


def _prune(now):
    for draft_id in [key for key, (_, draft) in _pending.items() if draft["expires_at"] <= now]:
        del _pending[draft_id]


def queue_draft(admin_dir, user_id, device_id, details):
    target = (user_id, device_id)
    with _lock:
        if not any(phone["id"] == device_id for phone in device_pairing.list_phones(admin_dir, user_id)):
            return None
        now = int(time.time())
        _prune(now)
        if len(_pending) >= MAX_PENDING_TOTAL or sum(owner == target for owner, _ in _pending.values()) >= MAX_PENDING_PER_PHONE:
            raise OverflowError("The phone has too many pending drafts. Review them and try again.")
        draft = {**details, "id": str(uuid4()), "expires_at": now + DRAFT_LIFETIME_SECONDS}
        _pending[draft["id"]] = target, draft
        return {"id": draft["id"], "expires_at": draft["expires_at"]}


def drafts_for_phone(user_id, device_id):
    with _lock:
        _prune(int(time.time()))
        return [draft.copy() for target, draft in _pending.values() if target == (user_id, device_id)]


def dismiss_draft(user_id, device_id, draft_id):
    with _lock:
        _prune(int(time.time()))
        entry = _pending.get(draft_id)
        if not entry or entry[0] != (user_id, device_id):
            return False
        del _pending[draft_id]
        return True


def discard_phone_drafts(user_id, device_id):
    with _lock:
        for draft_id in [key for key, (target, _) in _pending.items() if target == (user_id, device_id)]:
            del _pending[draft_id]
