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

## Phase 26 — Paired-device TLS transport

Portable file exchange remains available. A second backend path now uses the existing opt-in private TLS pairing listener for explicit one-shot synchronization. It does not start a listener or daemon by itself and is not installed into the phone prototype yet.

An existing phone pairing must receive a separate owner grant. Use the paired device ID from the existing list command and the independent phone backend's replica ID:

```bash
.venv/bin/python scripts/manage_private_pairing.py --config LAPTOP_CONFIG --port OWNER_PORT bind-replica DEVICE_ID PHONE_REPLICA_ID --datasets core notes archive journals
.venv/bin/python scripts/manage_private_pairing.py --config LAPTOP_CONFIG --port OWNER_PORT unbind-replica DEVICE_ID
```

Binding approves the phone replica on the receiver. The initiating phone backend must also approve the receiver replica through its local owner command. Both replicas retain separate storage and account credentials. Unbinding removes transport permission; revoking the entire phone credential stops its existing paired access as well. Previously accepted memory is not erased by revocation.

The backend client reads an owner-only peer profile with version=1, origin, token (the scoped phone credential), local_replica_id, remote_replica_id and ca_file. The HTTPS origin must be a numeric RFC1918 IPv4 or loopback address, without userinfo/path/query. Its supplied CA and certificate hostname are checked; HTTP, redirects, public hosts and certificate bypass are not supported. Native encrypted-profile integration and convenient profile enrollment are the next stage; this document does not ask the owner to paste credentials into commands or hand-edit a live profile.

Given an enrolled peer profile and existing local account config:

```bash
.venv/bin/python scripts/sync_paired_memory.py --config LOCAL_CONFIG --port LOCAL_PORT --peer PRIVATE_PEER_PROFILE
```

Default selection is all granted datasets; --datasets notes selects a subset. The client pulls, imports, pushes and re-reads accepted remote state. It reports conflict counts, preserving both candidates for the existing owner review workflow. Interrupted work can be retried, but a multi-page/multi-dataset run is not a whole-account transaction. Fixed per-request timeout, page and collection limits apply; there is no background retry daemon.

Repeatable synthetic transport qualification:

```bash
.venv/bin/python scripts/qualify_replica_transport.py
```

The qualifier generates disposable certificates and runs two localhost backends. It verifies TLS, all supported datasets, independent offline work, conflicts, retry and revocation. This is not a physical phone or Wi-Fi deployment claim. Existing legacy-format, attachment, identity, raw-chat and global-forgetting boundaries still apply.

## Phase 27 — Enrollment without editing a profile

The owner can now issue a private one-use invitation that includes the approved replica IDs and datasets. Use the independent phone backend's replica ID from the identity command. On the owner backend:

```bash
.venv/bin/python scripts/manage_private_pairing.py --config OWNER_CONFIG --port OWNER_PORT issue-replica PHONE_REPLICA_ID --datasets core notes archive journals --out /private/path/invitation.json
.venv/bin/python scripts/manage_private_pairing.py ca-fingerprint --ca-file /path/to/owner-ca.pem
```

The invitation expires in five minutes. Transfer it and the public CA certificate through your trusted local route. Verify the displayed SHA-256 fingerprint independently from the owner console; it is a public value. Do not place an invitation code or pairing token in command arguments.

On the initiating backend, the new command creates its profile and managed CA copy:

```bash
.venv/bin/python scripts/enroll_paired_memory.py --config LOCAL_CONFIG --port LOCAL_PORT enroll --invite /private/path/invitation.json --origin https://PRIVATE_IP:TLS_PORT --ca-file /path/to/owner-ca.pem --ca-sha256 VERIFIED_PUBLIC_SHA256 --out /private/path/peer.json
```

There is no JSON credential editing. A successful command verifies the grant and approves the receiver locally, but transfers no memory. Use the existing sync_paired_memory.py command afterward to synchronize.

If setup saved a pending profile before interruption, finish it with:

```bash
.venv/bin/python scripts/enroll_paired_memory.py --config LOCAL_CONFIG --port LOCAL_PORT resume --profile /private/path/peer.json
```

Resume reuses the saved credential and does not redeem another code. Profile, managed CA and pending state are owner-only files. Existing or modified credentials are not overwritten. If a response was lost before pending state could be saved, request a new invitation; the owner can revoke an unused device entry using the existing pairing manager.

New credentials from this invitation flow access replica transport only. Older general phone pairings retain their existing rights. Device/grant revocation still stops later requests; enrollment does not silently replace a revoked credential. This is a POSIX backend workflow, not installed Android enrollment or an automatic reconnect daemon.

```bash
.venv/bin/python scripts/qualify_replica_enrollment.py
```

The qualifier uses disposable loopback TLS processes, synthetic data and private temporary profiles. It does not deploy to the physical phone or change its approved voice.

## Phase 28 — Bounded retries and last-run status

The sync command still makes one attempt by default. For a short foreground reconnect window:

```bash
.venv/bin/python scripts/sync_paired_memory.py --config LOCAL_CONFIG --port LOCAL_PORT --peer /private/path/peer.json --attempts 3 --retry-delay 2
```

Attempts are limited to five; delay is 0–10 seconds. Temporary connection loss and peer HTTP 502/503/504 can retry. TLS, identity, permission, snapshot and malformed-response errors stop immediately. No background service or automatic credential replacement is enabled. Ctrl+C cancels the run; already accepted changes remain and can reconcile on a later explicit run.

Read the last recorded status without loading account credentials or making a connection:

```bash
.venv/bin/python scripts/sync_paired_memory.py --peer /private/path/peer.json --show-status
```

Status is stored privately beside the canonical profile as `peer.json.sync-status.json`. States are running, retrying, succeeded, needs_review, unavailable, stopped or cancelled, with attempt counts and UTC recording time. Successful runs include conflict counts; needs_review requires the existing explicit conflict-review/resolve workflow. No automatic resolution occurs. A lock prevents overlapping runs for that profile.

The status is a snapshot, not a live connectivity indicator: power loss or force-kill can leave running/retrying visible until another explicit run. Transfer time is not bounded by the attempt count alone. Native Android storage/scheduling and physical Motorola/LAN qualification remain separate from this POSIX backend CLI.

## Phase 41 — Native encrypted enrollment adapter

An internal Android adapter now supports reviewed enrollment, pending resume, one explicit selected-dataset sync and local profile deletion. It is not exposed to WebView/agents and has no automatic background task or final settings UI. The full current owner credential is verified against the local backend before decryption; scoped peer credentials are sent only through pinned, hostname-verified TLS. Each phone-local account profile has a separate Keystore key and no-backup encrypted state file. The CA certificate, grant and pending scoped credential stay together; the Python adapter uses memory rather than plaintext staging files. Original native pairing and CLI files are unchanged.

If verification/trust fails after encrypted pending save, explicit resume uses that same credential. A lost redemption response or encryption failure before save can leave a server credential requiring owner review; resume cannot invent a missing credential. Explicitly forgetting the local profile does not revoke the server credential or remove replica trust. One sync attempt may retain already accepted pages if later work fails, and conflicts remain explicit.

Verification: 100 Python tests, 23 Android units, real disposable TLS protocol transfer and three physical Keystore/restart/Java-Python callback cases passed. The TLS qualifier used a memory-backed bridge; the phone tests did not perform full native enrollment or memory transfer. Phase 42 must qualify that combined path before claiming phone/laptop synchronization ready for daily use. No final app design or approved voice changes.

## Phase 42 — Full native interoperability

The actual PhoneMemorySync adapter now passed physical Motorola enrollment, four-dataset transfer/read-back, restart resume, explicit reconnect and revoked/removed-trust refusal against a disposable pinned TLS peer. Account/token changes, ungranted datasets and UI-thread execution were refused. Host observations confirmed real synthetic data transfer and no repeat credential issuance. All temporary APKs/tunnel removed; approved voice unchanged.

This qualification used a temporary ADB reverse mapping to peer loopback. It establishes native/embedded/Keystore/Python TLS interoperability, not direct Wi-Fi or cable-free operation. Phase 43 must check direct private-LAN transport. No real user memories were synchronized and no final UI/daily-use app was installed.

## Phase 43 — Direct Wi-Fi data path

The complete native adapter passed private-Wi-Fi TLS enrollment, four-dataset transfer/read-back, restart/reconnect and revocation/trust/account refusal on the Motorola. The peer observed the expected phone Wi-Fi source; no ADB tunnel was created. USB was attached only for instrumentation control; physically unplugged operation is not established by this run.

The laptop's default-drop UFW blocked the initial TCP connection. The owner explicitly approved and manually added a phone-only temporary rule, then removed it after the test. Post-removal TCP probe is blocked again; no privileged firewall diff was available. This does not silently configure a permanent sync listener or permanent firewall opening. Final owner consent/connection controls and daily-use packaging remain separate.
