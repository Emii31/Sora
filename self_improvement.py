"""Explicit owner-directed self-improvement admission.

This layer turns a deliberate "improve yourself" request into a tracked coding
job. Ordinary inability replies never trigger it implicitly. Bounded task
modules may be learned automatically after external tests pass; core Android,
permissions, private data, and device-action changes are staged for review.
"""
import re

import code_engine
import coding_jobs
import skill_agent


_CORE_MARKERS = re.compile(
    r"\b(?:android|apk|permission|camera|microphone|screen|phone|call|sms|github|install|database|core|native|system)\b",
    re.I,
)


def task_from_request(text):
    if not isinstance(text, str) or len(text.strip()) > 1200:
        raise code_engine.CodingError("Describe the capability within 1,200 characters.")
    value = text.strip()
    match = re.fullmatch(
        r"(?:improve yourself(?:\s+so\s+you\s+can)?|make yourself able to|learn how to)\s+(.+)",
        value,
        re.I | re.S,
    )
    if not match or not match[1].strip():
        raise code_engine.CodingError(
            'Say “Improve yourself so you can …” when you explicitly want me to write and test a capability.'
        )
    return match[1].strip()


def classify(task):
    return "core_change" if _CORE_MARKERS.search(task) else "learned_module"


def submit(text, *, activate=True):
    task = task_from_request(text)
    kind = classify(task)
    if kind == "core_change":
        return {
            "ok": False,
            "self_improvement": True,
            "state": "needs_staged_build",
            "active_changed": False,
            "request": task,
            "reply": (
                "I can prepare that as a staged Sora core change, but it needs a reviewed build and installation. "
                "I will not change phone permissions, native code, or device controls silently."
            ),
        }
    result = coding_jobs.submit(task, activate=activate)
    return {
        **result,
        "self_improvement": True,
        "state": result.get("state", "queued"),
        "request": task,
        "authorization": "explicit_owner_request",
        "reply": result.get(
            "reply", "I started writing and testing that capability after your explicit request."
        ),
    }


def status(directory):
    job = coding_jobs.read(directory)
    if job is None:
        return {"self_improvement": True, "state": "none", "reply": "No self-improvement request is active."}
    return {
        "self_improvement": True,
        "job_id": job["id"],
        "state": job["state"],
        "reply": coding_jobs.progress(job),
    }
