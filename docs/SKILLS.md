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
