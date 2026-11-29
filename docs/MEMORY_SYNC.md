# Offline core-memory exchange

This backend feature lets two independent Sora accounts exchange their human/persona core blocks while continuing to work separately offline. Neither device is the permanent canonical server. It does not yet synchronize archival slots, notes, journal entries, identity fields or chat history.

The currently installed phone prototype has not been upgraded with this feature. The commands below are for a backend running this source and its own local account config. Device transport and app integration remain deferred.

## Owner workflow

Run from /mnt/data/Companion/Miru. Replace LOCAL_CONFIG with that backend's existing local launcher config and PORT with its loopback port. Do not paste credentials into arguments.

```bash
.venv/bin/python scripts/memory_sync.py --config LOCAL_CONFIG --port PORT identity
.venv/bin/python scripts/memory_sync.py --config LOCAL_CONFIG --port PORT trust OTHER_REPLICA_ID
.venv/bin/python scripts/memory_sync.py --config LOCAL_CONFIG --port PORT export --out /private/path/core-export.json
```

Read each device's identity and approve the other device's replica ID on each side. Export is an explicit collection of private memory. Copy the file between your own devices through a trusted local transfer, then import it into the receiving backend:

```bash
.venv/bin/python scripts/memory_sync.py --config LOCAL_CONFIG --port PORT import --file /private/path/core-export.json
```

An import does not approve the sender. Account IDs and credentials are never copied. Bundle files are owner-only plaintext; the checksum is not encryption or a sender signature. No automatic import watcher or network listener is enabled by these commands.

## Conflicts

Different offline edits preserve the current local text and retain the incoming candidate. Export a private review file:

```bash
.venv/bin/python scripts/memory_sync.py --config LOCAL_CONFIG --port PORT conflicts --out /private/path/review.json
```

Review both versions, then use that entry's id and expected_version:

```bash
.venv/bin/python scripts/memory_sync.py --config LOCAL_CONFIG --port PORT resolve --id CONFLICT_ID --expected-version REVIEWED_VERSION --choice incoming
```

Use --choice local to keep the local version. A new local edit invalidates the reviewed version; review again instead of retrying blindly. Export the resolved state and import it on the other device. Existing output files are never overwritten; use a fresh filename.

Clearing a core block travels as a retained tombstone. Old packets cannot resurrect the earlier causal version. An independent offline edit versus a deletion still needs review. This does not erase that fact from chat or archival memory and does not promise global forgetting.

## Repeatable qualification

```bash
.venv/bin/python scripts/qualify_memory_sync.py
```

This uses only disposable accounts, synthetic memory and localhost HTTP servers. It needs permission to bind loopback sockets, starts no model and removes its temporary account directories afterward.

## Phase 25 — Notes, archival memory and journals

The same approved replica IDs now cover three typed datasets. Keep using the ordinary identity/trust commands once per device. Add --dataset notes, --dataset archive or --dataset journals before the subcommand:

```bash
.venv/bin/python scripts/memory_sync.py --config LOCAL_CONFIG --port PORT --dataset notes export --out /private/path/notes.json
.venv/bin/python scripts/memory_sync.py --config LOCAL_CONFIG --port PORT --dataset notes import --file /private/path/notes.json
.venv/bin/python scripts/memory_sync.py --config LOCAL_CONFIG --port PORT --dataset archive conflicts --out /private/path/archive-review.json
.venv/bin/python scripts/memory_sync.py --config LOCAL_CONFIG --port PORT --dataset archive resolve --id CONFLICT_ID --expected-version REVIEWED_VERSION --choice incoming
```

Notes keep their IDs and creation dates; revisions remain local to each backend. Managed slots include metadata and their canonical main.md file as a unit. Journals include structured JSON and their Markdown twin. Standalone Markdown is supported under the normal memory domains; internal writer queues and generated index.md are excluded. The index is rebuilt locally.

Export collects snapshot-checked pages before publishing a private file. If memory changes during collection, export fails without writing the output; retry with a fresh filename. Imports are resumable across pages, not one whole-library transaction. A failed import or unfinished index rebuild recovers before ordinary memory-consuming requests. Other account authentication/management remains usable.

Record size is bounded to 65,536 characters, pages to four records, and private CLI packages to 32 MiB. Existing causal-device/conflict limits remain. Noncanonical legacy slot paths fail closed; orphan main.md and Markdown-only legacy journals are not migrated. No attachments, model/provider/account files, identity fields or chat history are copied by these adapters. Packages remain owner-only plaintext and must use trusted local transfer.

The previously described core-only limitation is superseded for these supported datasets. This remains backend portable exchange; automatic transport and the installed phone app have not been changed.
