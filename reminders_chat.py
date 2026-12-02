"""Deterministic explicit reminder commands, including bounded relative dates."""
from datetime import timedelta
import re
import sqlite3
from uuid import UUID
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from flask import jsonify
from werkzeug.exceptions import HTTPException

import reminders
import reminders_api
import user_settings

HELP = ("Use /reminder timezone Asia/Dhaka, /reminder add TIMEZONE YYYY-MM-DD HH:MM | TITLE, "
        "/reminder list, /reminder read ID, /reminder edit ID REVISION TIMEZONE YYYY-MM-DD HH:MM | TITLE, "
        "or /reminder cancel ID REVISION. You can also say: Remind me tomorrow at 9 AM to drink water.")


def is_reminder_command(text):
    return text.split(maxsplit=1)[:1] == ["/reminder"] or bool(
        re.match(r"remind me (?:today|tomorrow|at|in|on|to)\b", text, re.I))


def natural(text):
    relative = re.fullmatch(r"remind me in (\d{1,4}|[a-z]+) (minutes?|hours?) to (.+)", text, re.I)
    if relative:
        word, unit, title = relative.groups()
        counts = dict(zip(('one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve'), range(1,13)))
        count = int(word) if word.isascii() and word.isdecimal() else counts.get(word.lower(), 0)
        minutes = count * (60 if unit.lower().startswith('hour') else 1)
        if not 1 <= minutes <= 1440:
            raise reminders.ReminderError("Use a duration from 1 minute to 24 hours.")
        zone = user_settings.get().get("timezone")
        if not zone:
            raise reminders.ReminderError('Set your timezone first. Say "Set my reminder timezone to Asia/Dhaka".')
        try:
            due = reminders.utc_now() + timedelta(minutes=minutes)
            # Existing schedules have minute precision. Never round a relative deadline early.
            rounded = due.replace(second=0, microsecond=0)
            if rounded < due:
                rounded += timedelta(minutes=1)
            local = rounded.astimezone(ZoneInfo(zone))
        except (ValueError, ZoneInfoNotFoundError):
            raise reminders.ReminderError("Set a valid IANA timezone before saving a reminder.") from None
        return reminders_api.store().create(title, local.strftime('%Y-%m-%d %H:%M'), zone, fold=local.fold)
    match = re.fullmatch(r"remind me (today|tomorrow) at (\d{1,2})(?::(\d{2}))?\s*(am|pm) to (.+)", text, re.I)
    if not match:
        raise reminders.ReminderError("Please specify today or tomorrow, a time with AM/PM, and what to remember. " + HELP)
    zone = user_settings.get().get("timezone")
    if not zone:
        raise reminders.ReminderError("Set your timezone first, for example: /reminder timezone Asia/Dhaka")
    day, hour, minute, period, title = match.groups()
    hour, minute = int(hour), int(minute or 0)
    if not 1 <= hour <= 12 or minute > 59:
        raise reminders.ReminderError("Use a valid time, for example 9:30 AM")
    try:
        date = reminders.utc_now().astimezone(ZoneInfo(zone)).date()
    except (ValueError, ZoneInfoNotFoundError):
        raise reminders.ReminderError("Set a valid IANA timezone with /reminder timezone") from None
    if day.lower() == "tomorrow":
        date += timedelta(days=1)
    hour = hour % 12 + (12 if period.lower() == "pm" else 0)
    return reminders_api.store().create(title, f"{date.isoformat()} {hour:02}:{minute:02}", zone)


def execute(text):
    if re.match(r"remind me\b", text, re.I):
        row = natural(text)
        return {"reply": f"Reminder saved for {row['local_time']} ({row['timezone']}): {row['title']}", "reminder": row}
    header, separator, title = text.partition("|")
    words = header.split()
    if words == ["/reminder"]:
        return {"reply": HELP}
    if len(words) < 2:
        raise reminders.ReminderError(HELP)
    action, args = words[1], words[2:]
    if action == "timezone" and len(args) == 1 and not separator:
        result = user_settings.update({"timezone": args[0]})
        if not result.get("ok"):
            raise reminders.ReminderError("Use a valid IANA timezone, such as Asia/Dhaka")
        return {"reply": f"Reminder timezone set to {args[0]}."}
    store = reminders_api.store()
    if action in {"add", "edit"} and separator:
        if action == "add" and len(args) == 3:
            zone, day, time = args
            row = store.create(title.strip(), day + " " + time, zone)
        elif action == "edit" and len(args) == 5:
            identity, revision, zone, day, time = args
            row = store.edit(identifier(identity), number(revision), title.strip(), day + " " + time, zone)
        else:
            raise reminders.ReminderError(HELP)
        return {"reply": f"Reminder saved for {row['local_time']} ({row['timezone']}): {row['title']}", "reminder": row}
    if separator:
        raise reminders.ReminderError(HELP)
    if action == "list" and len(args) <= 1:
        page = store.list(number(args[0]) if args else 0)
        return {"reply": "No reminders." if not page["reminders"] else "\n".join(
            f"{row['title']} — {row['local_time']} ({row['timezone']}); {row['state']}; ID {row['id']}; revision {row['revision']}"
            for row in page["reminders"]), **page}
    if action == "read" and len(args) == 1:
        row = store.read(identifier(args[0]))
        return {"reply": f"{row['title']} — {row['local_time']} ({row['timezone']}); {row['state']}; revision {row['revision']}", "reminder": row}
    if action == "cancel" and len(args) == 2:
        row = store.cancel(identifier(args[0]), number(args[1]))
        return {"reply": "Reminder cancelled.", "reminder": row}
    raise reminders.ReminderError(HELP)


def identifier(value):
    try:
        return str(UUID(value))
    except ValueError:
        raise reminders.ReminderError("Use a reminder ID from /reminder list") from None


def number(value):
    if not value.isascii() or not value.isdecimal() or len(value) > 18:
        raise reminders.ReminderError("Use the numeric revision or offset returned by /reminder list")
    return int(value)


def reminder_chat_response(text, *, has_attachment, remote_launcher):
    try:
        reminders_api.require_account()
        if remote_launcher or has_attachment:
            raise reminders.ReminderError("Use reminder commands on the local backend without attachments")
        result = execute(text.strip())
    except reminders.ReminderError as error:
        return jsonify({"kind": "reminder_command", "error": str(error)}), error.status
    except HTTPException as error:
        return jsonify({"kind": "reminder_command", "error": error.description}), error.code
    except sqlite3.Error:
        return jsonify({"kind": "reminder_command", "error": "Reminder storage is unavailable; retry when ready"}), 503
    return jsonify({"kind": "reminder_command", **result})
