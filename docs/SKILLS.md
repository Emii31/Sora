# Owner-reviewed task skills

Sora supports immutable, declarative skill proposals. The local device owner reviews and approves an exact version/digest before execution. This works on a local owner backend, including the phone's embedded backend; paired remote credentials do not gain review/execution authority. Final phone review UI remains deferred.

Supported capabilities:

| Capability | Approved settings | Effect |
| --- | --- | --- |
| text.checklist | Optional heading | Return Markdown from supplied lines |
| notes.checklist | Note title, optional heading | Save supplied lines as one personal note per request UUID |

Example owner CLI (run from the repository):

```bash
.venv/bin/python -m scripts.manage_skills --config LOCAL_CONFIG --port LOCAL_PORT propose packing-note --name 'Packing note' --description 'Save my packing checklist' --heading 'For my trip' --save-note-title 'Packing'
.venv/bin/python -m scripts.manage_skills --config LOCAL_CONFIG --port LOCAL_PORT review packing-note 1
.venv/bin/python -m scripts.manage_skills --config LOCAL_CONFIG --port LOCAL_PORT preview packing-note 1
.venv/bin/python -m scripts.manage_skills --config LOCAL_CONFIG --port LOCAL_PORT approve packing-note 1 REVIEWED_DIGEST --confirm
.venv/bin/python -m scripts.manage_skills --config LOCAL_CONFIG --port LOCAL_PORT run packing-note 1 REVIEWED_DIGEST --request-id REQUEST_UUID
```

The run command reads checklist lines from standard input. Use a new canonical UUID for an intentional new invocation; reuse the same UUID and identical text only to retry a lost response. The notes capability prints a JSON receipt containing the note ID and outcome; legacy text-only skills still print Markdown. Preview never creates notes.

API: submit the existing six proposal fields with capability notes.checklist and settings containing title/heading. Approve through the existing explicit digest/confirm endpoint. POST /api/skill-proposals/ID/VERSION/run takes digest, text and request_id for note skills. Execution remains local-owner bearer only and refuses disabled/unselected/unapproved versions. Personal note content is available through the existing notes API.

A retry does not overwrite subsequent edits or resurrect a deleted note. The response reports existing_note or note_deleted. The invocation ledger stores a request fingerprint and note identity, not another copy of source text. Note plus execution record commit atomically in the existing DELETE-journal SQLite stores; changing to WAL requires a different durability design and currently returns a conflict. This is a fixed built-in capability, not arbitrary code execution, downloaded plugins or autonomous code modification.

## Explicit chat commands

The local device owner can use /skill list [OFFSET], /skill read ID VERSION, /skill preview ID VERSION, and /skill run ID VERSION REVIEWED_DIGEST [REQUEST_UUID] followed by a newline and input lines. Note skills require the UUID; identical retry across chat and the owner API uses the same invocation ledger. Deleted-note replay explicitly reports that no new note was created. These are backend commands; final app controls can supply identifiers automatically.

Commands do not approve/disable/select skills; existing explicit owner review remains authoritative. They do not enter the model or append to chat history. Paired phone credentials, guest accounts, query-only credentials, attachments and remote-launcher forwarding cannot use this path. A phone-local owner account retains the same loopback authority.

## Agent discovery and proposals

Tool-enabled chat exposes inspect_skills and propose_skill. They list/read versioned proposals and submit only text.checklist or notes.checklist configurations. New/changed versions require explicit owner review. Resubmitting an existing version never changes its approval or disabled/selected control. No agent execution/approval tool, arbitrary code import or package installation is provided. Fast local text mode remains tool-free.

Authority comes from server-verified direct-loopback full-owner bearer authentication, not a user-supplied account ID or model arguments. Background batches must consist entirely of verified messages for that account. Unverified/mixed/proactive contexts fail closed. No bearer token is copied into chat history or background message metadata. The real registry/backend path is qualified; live LLM decisions about when to propose a skill and final native UI remain unverified.

## Compact local drafting

The full companion prompt currently exceeds the installed small model's active context budget. For explicit drafting use:

```text
/skill draft notes.checklist
Create a reusable Packing Note skill that saves my supplied lines as a note titled Packing.
```

Use text.checklist for formatting without note creation. The natural-language request must fit 600 characters and 1,200 UTF-8 bytes. This invokes only the configured loopback chat model with a compact schema-constrained request; no remote/cloud fallback, tools, approval or execution. The response contains the exact version/digest for the existing owner review path. Inspect and approve the actual generated configuration before running it. Existing approved/disabled duplicates retain their decisions, and changed generated content may create a new pending version; drafting retries do not promise semantic deduplication.

Unavailable/unsupported structured-output models and invalid output fail without saving a proposal. The 45-second request timeout has no retries. Actual laptop draft cases took 9–23 seconds in the corrected qualification; this is not daily voice latency or a phone benchmark. No claim is made that ordinary tool-enabled chat automatically proposes skills correctly with the small model.
