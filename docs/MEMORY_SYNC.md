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
