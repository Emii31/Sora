# Architecture Audit

## Overview
Miru (the base for Sora) is a cross-platform companion application with a Python backend and multi-platform frontend (Tauri/Rust for desktop, Capacitor for Android).

## Component Breakdown

### Backend
- **Core**: `app.py`, `core.py`, `companion.py`.
- **Logic**: `care_engine.py`, `miru_emotion.py`, `attention_engine.py`.
- **Storage/Memory**: `storage.py`, `core_memory.py`, and `memory.py` manage persistent data using JSON files stored in a directory-structured file system (defaulting to `data/`). Key storage paths include `timeline.json`, `chat_history.json`, and various log files (`emotion_log.json`, `attention_log.json`).
- **AI Configuration**: `ai_config.py` manages a 3-tier system (vision, chat, memory), storing admin-managed credentials in `data/_admin/ai_config.json`.
- **Launcher**: `linux_launcher.py` (X11 only, explicitly rejects Wayland via `x11_session_available()`), `miru_launcher.py`.

### Desktop
- **Frontend**: Tauri-based shell (`src-tauri/`).
- **Preview**: PySide6/Qt Linux preview (`linux_pet.py`, `windows_launcher.py`).

### Mobile
- **Android**: Capacitor/native Android client (`miru-mobile/`).

### Communication
- Uses a mix of SSE (`sse.py`), API tools, and local memory databases.

## Known Unknowns / Unverified Behavior
- **Local Inference Routing**: Routing and offline capabilities remain undecided. `ai_config.py` handles provider settings; `model_library.py` contains character/avatar models and should not be confused with language-model routing.
- **Wayland Compatibility**: `linux_launcher.py` explicitly rejects Wayland.
- **Python Version**: Upstream baseline requires Python 3.12. Compatibility with other versions (such as local Python 3.11/3.14) is unverified.
- **Third-party Assets**: Live2D files are missing/not redistributed in the public source.

## Audit Findings (Representative Paths)
- **Startup**: `linux_launcher.py` -> `windows_launcher.py` -> `desktop_main()`.
- **Memory**: `storage.py` provides atomic JSON read/write helpers and directory management; `core_memory.py` manages higher-level memory state.
- **Chinese Text/Branding**: Potential hardcoded Chinese strings and assets in `assets/brand/` or duplicated UI templates. Need to audit `assets/js/` and templates.

## Offline voice input

The backend's authenticated `POST /api/voice/transcribe` route accepts short mono PCM WAV uploads. `voice_input.py` validates the format and calls the explicitly configured local Vosk model. Clients receive a transcript in the response and use the regular chat route when the user sends it.

## Offline voice output

The authenticated `POST /api/voice/synthesize` route resolves a saved assistant reply in the caller's recent chat. `voice_output.py` passes the text on stdin to the configured local synthesizer and returns a WAV. `SORA_QWEN_VOICE_DIR` selects the approved voice using Qwen3-TTS Base and a pre-encoded reference. Without that setting, Piper uses its existing explicit model path and pacing presets. The client owns playback timing and interruption.

## On-request camera input

The authenticated `POST /api/camera/describe` route takes one still frame and returns a description. `camera_input.py` normalizes the frame in memory and calls the configured loopback vision model directly. Client code owns capture and device permissions. The description is returned only to the request caller.

## Shared memory

Connected devices can read and update one account's memory through the laptop's authenticated APIs. The account determines the storage directory for Markdown, slots, core memory, and chat history. Clients revalidate cached reads against the backend. The opt-in pairing backend issues an independently revocable phone credential for the existing laptop account. The backend has separate owner loopback and scoped phone HTTPS listeners. Both USB and direct private Wi-Fi transport were verified with a physical Motorola. A native Android client persists a scoped CA and phone credential in an encrypted no-backup profile. The native client checks the imported CA fingerprint against an independently obtained value before contacting the server. Both trust import and profile persistence passed separate Motorola tests. The ordinary Android app entry point remains deployment work.

## Personality in full and fast chat

Both chat modes use the active character. The full agent adds core memory and relationship context. The fast loopback prompt uses a compact persona, recent turns, and bounded excerpts of the active account's human and relationship core memory. Speech uses the saved reply and a caller-selected Piper delivery preset.

## Phase 4.26 live Liquid terminal prototype

`scripts/live_liquid_voice.py` coordinates laptop microphone capture, optional incremental Vosk recognition, the phone's Liquid streaming server, and buffered PipeWire playback. `voice_liquid_live.py` contains the cancellable stream and audio components. `scripts/liquid_phone.py` manages verified model caching, the owned Android runner, its CPU affinity and an ADB loopback forward. Enter cancels the current turn and begins listening again. Each prototype reply currently uses a reset context and the selected default interleaved chat voice. Integrating active-character context and account memory is the next backend phase.

## Phase 4.27 account-scoped live voice

The terminal now transcribes input locally, loads a `LocalVoiceContext` snapshot, requests a complete reply from `LocalVoiceBrain` using the existing loopback chat provider, and streams forced-text Liquid speech on the phone. The runner patch keeps the selected audio model and interleaving mode. Existing identity/core memory and bounded chat are read from the selected account; completed exchanges append to the same history under thread/process transaction locks. No new memory store, remote provider fallback or voice-controlled device tools are introduced. Recognition and voice synthesis are cancellable; the phone runner and ADB forward remain session-owned. See Phase 4.27 for measured delays and limitations.

## Phase 4.28 voice startup and playback policies

`LocalVoiceContext.warmup()` sends a one-token request through the existing loopback brain before the CLI listens. It does not append history. `LocalVoiceBrain` reports time to first token and completion; normal replies retain complete-response validation. The voice-only prompt removes duplicated instructions while preserving context sources and limits. `voice_playback_buffer()` selects short-reply streaming reserves; an explicit smooth-long option collects bounded PCM until generation ends before opening playback. Fixed buffer overrides take precedence. Setup warmup and per-turn timing are recorded separately in requested diagnostic reports. No synthesizer model, PCM rate or generation protocol changes were made.

## Phase 4.29 experimental sentence pipeline

An optional callback in the local brain feeds a conservative sentence buffer and bounded four-item queue. A dedicated speech worker synthesizes segments sequentially into one playback process while the brain continues. The coordinator retains the original completed reply and commits one exchange only after all stages succeed. Failure aborts the other connection; user cancellation stops and joins both workers. The private runner resets output modality and pending PCM at turn start, including after an aborted request. Sentence-level synthesis still resets model context per request and changes generated waveform/cadence; it remains off by default pending continuity and quality work.

## Phase 4.30 continuous text-to-speech session

`--continuous-speech` connects the local brain's raw text callback to one native Liquid inference job. `ContinuousLiquid` owns a per-turn input ID and separate SSE/control connections; small append-only updates share the same backbone and vocoder state. The native server retains one inference worker with three HTTP handlers for stream/input/cancel, and limits input/session activity. Prefix token checks prevent partial-word retokenization from changing accepted tokens. Final text is closed only after valid brain completion; both stages and playback must succeed before history is appended. The speaker uses the original user text for context. Defaults, model weights, existing app voice routes and account storage remain unchanged.

## Phase 4.31 playback diagnostics

An optional profiler creates and owns a dedicated virtual sink and recorder, sends fixed synthetic input through the existing phone runner and playback writer, and aligns the monitor recording to reference PCM. It also records phone process CPU time, thermal snapshots and chunk arrival timing. NumPy is isolated to the optional diagnostics requirements.

## Phase 4.32 phone CPU benchmarking

The phone runner accepts a validated per-session CPU mask and thread count. The benchmark applies each profile to both prefill and generation, captures playback through the virtual monitor, records affinity snapshots and checks exact PCM hashes. The terminal's ordinary runner uses its existing four-thread configuration.

## Personal notes

The authenticated notes API stores explicit notes in a per-account SQLite database on the laptop. Its create, list, read, edit and delete operations are available over the existing paired-phone listener. A revision check in the SQLite mutation protects against stale edits or deletes. The explicit `/note` chat commands call the same notes store and return a direct response outside conversation history and automated memory prompts.

## Phone review drafts

The authenticated laptop loopback route and explicit `/phone` chat commands create short-lived call or SMS drafts in the private pairing server process. The scoped credential identifies the target phone as well as the account. That phone can fetch or dismiss its drafts over private HTTPS through the native pairing client. Revocation removes its pending items and an authenticated HTTP 401 clears the saved pairing profile.

## Owner-reviewed skill proposals

The laptop owner can store and inspect immutable skill proposal versions in the account's SQLite database through authenticated loopback. The workflow is separate from the Python tool registry and normal chat. The current schema accepts settings for a checklist formatter. The owner's explicit approval binds a separate decision to the exact version and digest. An explicit request for an approved version can run the bounded checklist formatter on supplied text. The result is returned directly and kept out of chat history. The owner can disable future runs or select an exact approved version using persistent control events. The laptop CLI uses the same API for proposal review, execution and control changes. The owner can also preview an exact pending version with fixed sample text. See [Phase 8.7](phases/PHASE_08_07.md).

## Phone-first target

The existing pairing path is laptop-hosted. Standalone Android is the delivery target, starting with the repository's embedded backend and app-private data directory. The Motorola verified phone-local notes and restart persistence in a disposable embedded build. The standard debug packaging now builds with embedded Python 3.12 and optional Live2D wallpaper. The Motorola also verified note persistence in the full Python 3.12 debug APK under a temporary app ID. A temporary Android loopback inference server also verified real app chat and history recall. Production model packaging and data migration remain open. See [Phone-first phase 3](phases/PHASE_PHONE_03.md).

The Android-local chat API accepts an explicit completed-turn flag. A completed turn can take the pending batch immediately when no reply is generating. The existing single worker per account, saved-history path and ordinary quiet timer remain in place. See [Phone-first phase 4](phases/PHASE_PHONE_04.md).

The phone voice benchmark sends a recognized utterance to the authenticated completed-turn route, waits for its exact saved reply, and synthesizes that text on the device. Whisper, Qwen, Sopro and AAudio all run on the Motorola in the temporary harness. See [Phone-first phase 5](phases/PHASE_PHONE_05.md).

An explicit Android completed turn can request spoken reply copy through `voice_reply`. The fast local worker reuses the voice prompt and local account context. The saved reply remains the source for synthesis. See [Phone-first phase 6](phases/PHASE_PHONE_06.md).

The push-to-talk test activity uses Android AudioRecord for foreground, press-held input. A temporary local listener submits the bounded clip to resident Whisper, routes the transcript through the completed-turn app API, and plays the saved reply through Sopro. See [Phone-first phase 7](phases/PHASE_PHONE_07.md).

The recognition benchmark feeds the same in-memory microphone clip to two local decoders and retains only word-error scores and timings. Tiny remains the candidate for the single-decoder phone path. See [Phone-first phase 8](phases/PHASE_PHONE_08.md).

The authenticated native Android warmup route uses the same local voice prompt, history and memory context as fast voice chat. The provider caches the prefix from a one-token request whose output is discarded. The benchmark calls the route before the first voice turn. See [Phone-first phase 9](phases/PHASE_PHONE_09.md).

The Android debug push-to-talk screen uses separate warmup and capture workers. It verifies the disposable loopback session and active local profile before warming the chat prompt. Recording starts at the user's press and is indicated after AudioRecord starts. Production model lifecycle integration remains open. See [Phone-first phase 10](phases/PHASE_PHONE_10.md).

The optional Android debug voice bundle lets the activity own the inference process tree. It launches package-installed executables, loads models from private app data, and stops workers on screen exit. A native parent-death signal provides process cleanup if the app is killed. See [Phone-first phase 11](phases/PHASE_PHONE_11.md).

The Android debug voice app imports approved model files through the system picker, verifies each entry and publishes the complete pack to private storage. It prepares the embedded local account and primes Sopro without opening the speaker. See [Phone-first phase 12](phases/PHASE_PHONE_12.md).

## Backend phase 19 — Core memory mutations

Core-memory blocks retain value/label/limit with additive revision and initialized metadata. GET snapshots include exact content and revision; authenticated PATCH requires expected_revision and returns conflict on stale state. Compaction and background persona updates validate their input revision before writing. Storage uses a flushed temporary file and atomic replacement. This is single-process concurrency protection, not replica synchronization or global forgetting.

## Backend phase 20 — Pending memory durability

Each account owns memory/_slots/pending_chat.sqlite3. Pending entries are committed before debounce, claimed transactionally, recovered from interrupted running state after restart and removed only after successful batch processing. Failed work is retained after bounded retries. Account-authenticated /api/memory-processing exposes counts and explicit retry_failed, without transcript contents. One active backend process owns a database; delivery is at least once, not replica synchronization.

## Backend phase 21 — Persona work lifecycle

Persona state records failure_count and retry_after. Failures retain bounded pending input; successful asynchronous writers subtract only their input snapshot. One persona worker runs per account instance. Eligible persisted work resumes on later authenticated requests/chat batches. Processing status exposes counts and retry metadata without transcript content. At-least-once replay, global forgetting and independent replicas remain separate concerns.

## Backend phases 22–24 — Core-memory replica exchange

An account-local memory_replica.sqlite3 records replica identity, approved peer IDs, per-block version vectors, conflicts and durable application intents. Core JSON remains the application projection and uses its existing revision CAS. Interrupted imports recover or retain a competing local edit as a conflict. Deletions persist as tombstones; there is no timestamp-based winner. Local owner APIs and CLI exchange strict core-memory packets without auth/provider/account files. One process owns each replica store. Full archive/notes/journal sync and device transport remain separate.

## Backend phase 25 — Typed memory datasets

The causal engine now supports separate replica stores for notes, archive and journals sharing the core replica identity and approved peers. Notes project into the existing notes SQLite table using receiver-local revisions; slots and journals project as metadata/text or JSON/Markdown logical pairs. Durable intents recover compatible partial writes and retain competing owner changes as conflicts. Index rebuilds are tracked durably and retried before memory-consuming routes. Dataset exports use four-record pages with snapshot checking; CLI packages are private owner-selected files. Runtime queues/configuration/credentials and raw chat remain outside sync.

## Backend phase 26 — Paired transport boundary

The private TLS listener admits explicit JSON POST status/pull/push endpoints for scoped phone credentials. Pairing-store replica grants pin device ID, account, peer/receiver replica IDs and dataset permissions. Existing local owner APIs remain off the private listener. The initiating replica uses local owner APIs plus a private-origin, CA-verified TLS peer client, pulling/pushing/re-reading causal records without auto-resolving conflicts. This is an explicit one-shot backend path; native profile integration and reconnect scheduling remain separate.

## Backend phase 27 — Bound enrollment

The pairing store now records replica-specific code metadata and a transport-only credential role. Replica redemption atomically creates the paired credential, dataset grant and role while consuming the nonce. Receiver identity/current peer approval are rechecked in a temporary account context. The enrollment client pins a single CA by independent DER SHA-256 fingerprint and creates a managed CA/profile plus private pending state. Fresh-process resume finishes publication/verification without reusing the invitation. Existing transport/profile v1 remains compatible; native enrollment remains deferred.

## Backend phase 28 — Foreground synchronization control

`sync_control.py` serializes invocations per canonical profile, runs a bounded number of attempts and publishes private atomic status snapshots. `Peer.request` classifies transient connection failures and selected gateway/service errors while preserving non-retryable TLS/protocol/authentication failures. The CLI reloads configuration and rechecks replica/grant state each attempt. It does not start a listener or background worker. Status records contain only state/timing/attempt/conflict metadata; accepted causal writes survive interrupted runs.

## Backend phase 29 — One-shot reminders

`reminders.py` owns account-local reminders.sqlite3 with UTC schedules, source IANA timezone, revisions and terminal states. Optional commitment IDs resolve against the existing unfinished-commitment reader at scheduling/claim/ack time. `reminders_api.py` supplies authenticated CRUD and transactional claim/ack endpoints; legacy paired-phone credentials are scoped through the existing endpoint whitelist, while replica-only credentials remain transport-only. `reminders_chat.py` handles explicit commands and bounded today/tomorrow AM/PM phrases without model inference. The registry discovers `manage_reminders` for tool-enabled chat. Delivery leases are consumer-bound, expire after 60 seconds and retain stable delivery IDs for client deduplication. No native alarm/polling worker was enabled; reminder schedules are not replica datasets.

## Backend phase 30 — Native local reminder consumer

ReminderDelivery separates the claim/post/receipt/ack order from Android APIs. SoraReminderClient implements bounded loopback HTTP and native notification/receipt handling. It runs every 15 seconds inside the existing user-enabled connection-service lifecycle and scopes receipts to MiruProfileStore active profile plus delivery UUID. Permission denial does not claim work, stored receipts suppress lost-ack reposts, and account/credential changes close prior work. No native alarm/reboot scheduling or final UI redesign was added. Physical notification qualification remains pending.

## Phase 30 device qualification

The current reminder path is qualified in the embedded Python 3.12 backend and existing Android companion service on the Motorola. Instrumentation uses a newly installed disposable package plus explicit opt-in/marker, preserves the separate approved voice package and exercises native permission, notification, receipt and process-restart behavior. Test-side reflection accommodates separate instrumentation/app DEX loaders without widening runtime APIs. No OS alarm/reboot scheduler or final UI changes.

## Backend phase 31 — Note-writing skills

notes.checklist reuses immutable approved proposal records and existing personal_notes.sqlite3. note_skill.py attaches that store to skill_proposals.sqlite3, rechecks current control under BEGIN IMMEDIATE and atomically inserts note plus UUID-bound invocation ledger. Requires account-local DELETE journals and FULL synchronization. Existing note CRUD/replication remains unchanged.

## Backend phase 32 — Owner skill chat adapter

skill_chat.py dispatches explicit /skill commands before model/remote routing. It enforces the same owner guard, then uses shared preview/execution functions in skill_proposals_api.py. Notes use Phase 31 atomic invocation receipts unchanged. No dynamic Python registry entries or approval routes were added.

## Backend phase 33 — Agent skill proposal boundary

Trusted built-in tools inspect_skills/propose_skill call skill_agent.py against the account-private proposal store. They cannot approve or run skills. core.py captures a server-derived authority boolean only in transient pending-message metadata, then resets/revalidates batch authority when entering the background reply worker. Local owner bearer/loopback, active account type and verified same-account batches are required. No token or authority flag is persisted in chat. Existing synchronous tool handlers retain that Flask worker context; fast text mode remains tool-free.

## Backend phase 35 — Compact skill drafting

skill_chat.py dispatches /skill draft text.checklist or notes.checklist before model conversation/forwarding. skill_draft.py uses a dedicated small prompt, constrained JSON response and current local chat-model connection, timeout 45s with no request retries, at most 256 output tokens, 600 characters/1,200 UTF-8 input bytes. It checks actual client loopback destination and owner authority before/after inference, validates generated data and submits through immutable proposal storage. No tools, approval, code import or execution. Ordinary inspect/preview/run commands retain their model-free path.

## Backend phase 36 — Local communication requests

local_phone_actions.py owns per-account local_phone_actions.sqlite3: draft → confirmed → released, plus cancelled/expired terminal states. Payload is immutable and digest checked before release; request UUID retries retain state and cannot change recipient/content. BEGIN IMMEDIATE serializes confirmation/release. local_phone_actions_api.py serves /api/phone-drafts/local with direct-loopback full local-owner authentication and no-store responses. A pending-only feed avoids history paging starvation. /phone local commands and prepare_phone_action create/read previews only. Existing phone_drafts.py and paired-device contracts remain unchanged.

## Native phase 37 — Local phone request review

LocalPhoneActionClient snapshots the active phone-local profile and full owner bearer, accepts only numeric loopback origins, refuses redirects/retries and rechecks profile/token before and after HTTP. SoraPhoneActionNotifications polls pending previews every 15 seconds only within the existing owner-enabled companion service and notification permission/channel. Private receipts contain request IDs only. Generic notices have no number/message; their immutable PendingIntents carry only profile/request IDs into the non-exported SoraPhoneActionActivity. The native Activity fetches the exact preview, uses FLAG_SECURE, checks handler availability, explicitly confirms/releases after owner tap and launches only ACTION_DIAL/tel or ACTION_SENDTO/smsto with exact sms_body. It never requests CALL_PHONE/SEND_SMS, runs arbitrary intents or infers contacts. Cancellation/expiry/owner change/release stop handoff. Release remains at-most-once and not a communication-sent receipt.

## Backend phase 38 — Selected contact directory

local_contacts.py stores owner-selected entries in per-account selected_contacts.sqlite3. Initial import hashes bind UUID retries without overwriting current edits; deletion clears readable fields and leaves a replay tombstone. Name matching uses NFKC/casefold/whitespace normalization against exact display names/explicit aliases, max 200 active entries and ten returned candidates. local_contacts_api.py serves direct-owner /api/local-contacts CRUD/lookup only. The lookup tool returns IDs/revisions/names/last-four hints; contact-mode prepare_phone_action requires one exact current match and redacts the target number field from its receipt. Owner POST /api/phone-drafts/local/from-contact with confirm_selection:true can explicitly choose an ambiguous candidate. Both create only a normal draft snapshot.

local_phone_actions.sqlite3 gains recipient_label with an additive default-empty migration. Empty labels retain legacy checksums; nonempty labels join the immutable checksum. Native phase 37 readers remain number/message compatible but do not yet render the new label; phase 39 will add that UI adapter and owner-selected contact import. No OS contact-provider access or contact-list replication exists in this phase.

## Phase 39 — Selected-contact native adapter

MainActivity's exact /contacts add dispatch is restricted to the current numeric-loopback /app page and active local profile. Non-exported SoraContactSelectionActivity verifies the full local-owner session via GET /api/local-contacts/access before querying one returned content URI with three phone columns. SelectedPhoneContactReader refuses non-row, malformed, denied and multirow results. An explicit native form validates a full international number and optional alias; an idempotent UUID save calls the existing contacts API only after owner confirmation. No new contact/call/SMS permission or production provider. LocalPhoneActionClient and PhoneActionPolicy preserve recipient_label through read/release, and native review shows name plus exact number. Production secure-window flags are requested but not retained on the qualified Motorola; screenshot protection remains unsupported by this evidence. Synthetic fixture provider exists only in the test APK.

## Phase 41 — Internal native memory-sync adapter

PhoneMemorySync invokes android_memory_sync through Chaquopy only off the UI thread, serializes native operations and uses LocalPhoneActionClient's account-bound fixed loopback memory-route allowlist. The owner credential stays on loopback. The active profile's SHA-256 selects a separate Android Keystore alias/no-backup file; PrivatePairingStore now supports explicit namespaces with its original constructor/key/file unchanged. No WebView bridge or final UI introduced.

The Python adapter validates pinned CA fingerprint, private numeric HTTPS origin, invitation, independent replica identities and exact dataset grant. Scoped remote credentials and CA/pending state are encrypted via native callbacks, with no Python profile/CA files. InlinePeer reuses the verified transport and guards the native session before remote requests. Pending resume performs status/identity checks before approving trust; ready state never restores removed local trust automatically. Explicit sync checks enrolled datasets and passes conflict summaries through. Accepted in-flight writes cannot be rolled back on a later account/network failure. Full native enrollment/transfer device qualification remains phase 42; phase 41 verified protocol, Keystore primitive and callback packaging separately.

## Phase 45 — Phone-local core memory editor

SavedCompanionView delegates Memory to CoreMemoryEditor; Conversation rendering stays intact. CoreMemoryEdit validates snapshot key/revision/limits and exact Unicode drafts. LocalPhoneActionClient now has fixed core GET/PATCH methods and structured rejected-status exceptions; no proxy, redirects or remote fallback. Editor renders exact snapshots, retains drafts on failed/stale writes, requires explicit latest-version review before rebasing, and routes empty saves through clear confirmation. Session guard and lifecycle callbacks close stale/private views; no automatic save or peer work. The debug-only test host is marker/package guarded and not a release component. Physical qualification used synthetic data and a separate dummy loopback failure fixture, not owner data or voice models.

## Current phone task/recognition checkpoint — 2026-12-03

Standalone phone voice uses the measured Small English quantized recognizer with the original native worker; approved Sopro synthesis/reference/settings and all 28 native libraries remain unchanged. Explicit note/reminder results are persisted through the same completed-voice reply-ID contract as the native bridge, preserving task status and typed command behavior. Natural field punctuation is parsed as delimiters, titles remain exact/duplicate-safe, and recognized ambiguous task templates clarify without mutation. Actual owner voice save/read accepted. Temporary diagnostic recording/transcripts deleted. Background reminder controls/delivery are next; final visuals and sync remain deferred.

## Phase 49 — Standalone reminder wake and owner controls

The authenticated `next-wake` projection exposes only the earliest scheduled time or outstanding lease expiry. Create/edit/cancel refresh the live native consumer only after database commit. `SoraReminderClient` retains durable stable-delivery receipts and claim/post/ack handling, now binds the complete current local session, bypasses proxies, coalesces refreshes and projects the next wake after delivery. Notification taps open functional reminder review rather than a remote client screen.

The existing `MiruConnectionService` has a distinct owner-enabled local mode: immediate foreground notification, embedded Python startup without voice models, bounded 60-second delivery wake lock and the reminder consumer only. No SSE, capture, phone-action consumer, microphone or remote worker starts in this mode. An immutable private receiver/AlarmManager exact wake can cold-start it after ordinary process death. Private time-only metadata is profile-bound; permission refusal, pause and live credential changes prevent delivery. Boot/time-change handling re-arms saved UTC deadlines after unlock, but physical reboot/deep-idle behavior remains unverified. Android force-stop requires reopening Sora. Idle alarm quotas and device battery policy can delay work.

Functional Reminders controls review/paginate saved schedules and revision-cancel a selected item after confirmation. Notification and special alarm permissions are requested only through owner action. New local mode defaults off. A build-time embedded test port (15049 versus normal 5001), marker/package-guarded debug host and disposable APKs isolate qualification from the approved phone app. Actual Motorola cold-process notification, cancellation, pause and session invalidation passed. This is functional integration; final visual design and sync remain deferred.

## Phase 50 — Voice drafts to existing native phone review

`spoken_tasks` routes explicit local phone CLI and bounded voice preparation through the existing completed-task reply protocol. `spoken_phone_tasks` requires full local-owner authority before contact reads, resolves only exact saved names/aliases, refuses ambiguous recipient/message delimiters, and delegates draft creation to the existing contact revision/resolution path. SMS content is preserved exactly after the single structural delimiter. Voice output says prepared/review required, never called/sent; speech cannot confirm or release. A failed history acknowledgement never re-executes the draft. Existing typed CLI behavior remains unchanged.

`PhoneRequestsActivity` provides a functional pending-request list, explicit selected-contact entry, and explicit launch of the existing exact-number/message review. Account/lifecycle checks invalidate stale views. No background phone-action consumer, service, automatic picker, new communication/contact permission or final design was added. Existing review owns one-time backend release and opens only ACTION_DIAL/ACTION_SENDTO after owner confirmation, leaving Android Call/Send to the owner. Physical qualification used synthetic contacts, cancelled the contact entry before the OS picker and intercepted all external handoffs on a separate port; no real communication/contact access. The existing Motorola secure-window limitation is not claimed fixed.

## Phase 51 — Passive hands-free capability baseline

A marker/package-guarded instrumentation probe adds debug-only recognition-service package visibility and queries explicit on-device support without microphone permission/startListening/downloads or Python/voice startup. Motorola reports API 37 and available service/offline-English metadata; this is not recognition-quality, locale-completeness, wake or battery evidence. The installed daily APK remains unchanged. Existing Vosk restricted wake grammar/model is available for a separate phone synthetic-audio qualification; accepted Small ASR/Sopro remain in use. No continuous-listening mode exists in the daily app yet.

Phase 52 qualifies Vosk via an opt-in wakeProbe Android-test source set and hash-pinned test-only AARs. Its stream decoder uses the existing three phonetic matches/confuser grammar, verified against a transferred manifest, with no audio capture. All 13 generated cases matched on Motorola at RTF .03392 and ~124.6MiB extra PSS in the probe. Native wake dependencies stay out of production APKs in this phase. Foreground microphone/capture lifecycle and connection to the accepted reply pipeline are next; no background listening is implemented by this test.

Phase 53 (in progress) adds optional `wakeRuntime` debug sources and hashed public assets. `ForegroundWakeInput` is loaded only on explicit foreground Enable. `VoskForegroundWake` checks current full local owner/profile/token/origin, permission and normal audio mode; its microphone closes before original PCM enters the existing nonce-bound voice bridge. Restricted Vosk wake plus full-vocabulary endpointing never replaces Small utterance ASR or Sopro synthesis. Saved-view/navigation exits stop listening; no background microphone or new service. Supplemental pinned libraries require an explicit updater hash manifest while every pre-existing native/model byte remains unchanged. Physical qualification and daily promotion are pending.

Phase 53 repair adds a fourth exact phonetic Hey Sora match after one consented matched phone replay improved from one to two wake repetitions. Original confuser cases remain rejected. Capture-ready UI follows actual AudioRecord recording state; fixed event names expose microphone start, accepted wake and cue availability without logging audio/transcripts. Wake acknowledgement uses LONG_PRESS on the enabled control and visible Heard Hey Sora status. No ASR/synthesis/native/model/endpoint-policy replacement.

Phase 53B optional ONNX wake probe keeps inference natives in androidTest only. Shared OnnxWakePipeline consumes exactly 1280 PCM16-range samples per 80ms frame, retains 480 prior samples, maintains a 76x32 mel ring and 16x96 embedding ring, suppresses five warmup frames and returns the supplied head score. CPU one-thread sessions with telemetry disabled matched host golden streams on Motorola. Optional fresh live-check debug variant has explicit Start/Stop, no Internet permission, no audio writes, and 90-second/foreground/audio-mode/permission lifecycle gates. Its model assets remain external build inputs; default/daily app gains no ONNX natives through these flags.

Phase 53B live checker was owner-started and accepted, then removed. It had no Internet permission, stored only bounded numeric counters, and used the same validated streaming pipeline. This proves own-voice wake in the checker; approved conversation integration and background wake are separate. Ordinary daily builds remain unchanged; the live variant is restricted to a fresh standard package by its installer and is not eligible for the strict approved-app updater.

Phase 53C optional custom runtime supplies an owner-accepted ONNX keyword decision through ForegroundKeywordDecoder, with per-turn latch and active-scope checks. Existing capture, account/nonce checks, Vosk endpoint-only command handling and unchanged Small/chat/task/Sopro bridge remain in place. Hash-verified custom assets initialize only during owner Enable. Strict updater preserves all 30 prior natives/models/assets, permits exactly the reviewed ORT pair/custom pack, and verifies graceful voice exit plus no owned processes before snapshot transfer. Deployment remains pending owner availability.

Phase 53C deployed candidate 443f2556 passed guarded data/voice preservation and owner full wake/reply acceptance. Foreground-only custom keyword spotting now feeds the original approved utterance/chat/task/speech bridge. Reminders were already paused and remain unchanged. Streaming sopro_tts remains the speaking path; no separate singing/music generator exists. Optional post-acceptance event counts were unavailable after phone disconnect.
# Phase 54 — Verified bounded background voice

The debug-only `soraBackgroundVoice` flag requires the accepted custom wake runtime. A visible owner control transfers fixed-port native voice ownership through `VoiceRuntimeLease` to a non-exported microphone foreground service. A one-use three-second ticket binds this start to the existing full local session without credentials in intents. The service has an ongoing Stop notification, 15-minute timeout and bounded CPU wake lock, with no persisted enable flag, boot entry or sticky restart. It reuses the existing accepted PCM utterance bridge and pauses capture during reply playback. Account, permission, notification and microphone failures stop the session; uncertain requests are not retried automatically. Reminder preferences remain independent. Owner verified screen-off wake, approved voice reply and notification Stop on the Motorola; the service was independently absent afterward. All-day endurance and extended interruption recovery remain separate.
## Phase 55 — Explicit session budget and private evidence (deployed, acceptance pending)

BackgroundVoiceSession is a pure Java 15/60-minute monotonic budget and non-content counter/sample model. The visible Activity selects a duration before its existing native-worker handoff; the service consumes it from the same private in-memory pending owner admission. Intent extras cannot select duration. Foreground notification, handler timeout and CPU lock use the chosen bound. Battery broadcasts observe charging during the session; BatteryManager supplies supported charge samples. Controlled shutdown writes one atomic private-cache report through BackgroundVoiceSessionEvidence after workers close. The file contains no owner identifiers, credentials, transcripts or audio, is OS-clearable, and never controls restart. After abrupt process death it may still describe the prior completed run; callers require freshness and independently check actual service state.


## Phase 55 repair capture path (2026-12-05)

Custom wake → bounded PCM capture → SpeechInputLeveler/SpeechCaptureDecision → unchanged native bridge/Whisper → local chat → unchanged approved Sopro playback. Endpoint words are hints only. Both capture rejection and bridge 422 give retry feedback and guarded rearm. Background startup runs a bounded authenticated VoiceChatWarmup first. Session report v2 adds capture_no_speech_count while retaining existing counters. Diagnostic short-context ASR remains outside the daily build.


## Recognition-window follow-up (2026-12-06)

Canonical scripts/android_voice/asr_worker.cpp preserves the bridge JSON-lines protocol; build_asr_worker.sh defaults to the original 512 floor, with explicit separately qualified 256 builds. Only recognition context changes, retaining 4 threads, English greedy decoding, no prior context and the same weights/library. Reviewed promotion requires exact APK/worker/model-manifest hashes and freezes every other native/wake/model byte. No speaker or microphone is required for synthetic production-worker qualification.


## Phase 56 native skill review

PhoneSkillsActivity reads existing declarative proposals through LocalPhoneActionClient, binding all HTTP operations to current local origin, profile and bearer. SkillReview validates immutable IDs/version/digest/settings. Sample preview has no note effect; approval, selected version and disable changes require explicit native confirmation and server revision/digest checks. No downloads, model calls or execution are added by this review layer. Account changes close the private view; leaving stops review. Foreground tests require an unlocked phone; separate client-only tests use a fresh synthetic app without opening an Activity.


## Phase 57 exact-input execution

Owner-only preview-input formats approved/enabled supported input without notes/run writes and returns raw UTF-8 input SHA256 plus declared effect. Native SkillInvocation binds immutable proposal, exact input and canonical UUID. App-private per-profile SkillInvocationStore atomically persists before HTTP execution and retains a bounded receipt; it is not an extra encryption layer. Existing transactional note_skill ledger remains authoritative for retry, edits, deletion and disabled/selected controls. Native UI never automatically retries/resumes; discarding a local link does not undo server work. Screen-free device qualification proves real process/AtomicFile recovery; native confirmation rendering remains pending.


## Phase 58 supported phone template creation

SkillTemplate constructs only text.checklist or notes.checklist metadata. PhoneSkillsActivity retains one ID per open creation form and submits through the account-bound client. Backend immutable version/digest and deduplication rules remain authoritative; creation neither approves nor executes. Returned metadata is checked and displayed for separate review. No arbitrary imported code or model-generated settings are accepted. Source/client qualification is separate from pending foreground UI acceptance and daily promotion.


## Phase 59 completed-voice skill preparation

spoken_tasks dispatches existing note/phone/reminder handlers before spoken_skills. The latter accepts bounded explicit listing and supported text/note checklist creation, with canonical account-scoped metadata deduplication. It only prepares pending proposals and persists the ordinary completed-task reply for the unchanged voice bridge. Approval/control/run remain separate native-reviewed actions; unsupported or compound execution requests are rejected. Real embedded-backend HTTP checks use synthetic text, not microphone input or voice playback.


## Phase 61 spoken reminder management

Completed voice dispatch adds explicit upcoming-list/read-title/cancel-title handling after existing note/phone handlers. ReminderStore keeps title selection and cancellation in its existing BEGIN IMMEDIATE transaction, searches all history with bounded results and refuses duplicate/punctuation-ambiguous matches. Cancelled unique rows replay unchanged; delivered rows remain protected and active leases are invalidated by existing cancellation. No schema/HTTP revision API/consumer activation changes. Spoken lists contain up to five active schedules with an upfront overflow notice.


## Phase 62 executable coding plane

CodeEngine is separate from fixed checklist proposals. The owner supplies a task/example contract or makes a natural coding request. A local model writes a JSON-to-JSON JavaScript function; the host runs expected-output checks in AndroidX JavaScriptSandbox, outside the owner process. It sends only source/input to execution, compares returned JSON externally, repairs malformed candidates or failing code with bounded retries, preserves existing regression examples and stores tested immutable source/digests. Active pointers use revision checks and selection history, including previous-active rollback that skips unselected candidates. Source diffs and old versions remain inspectable.

PhoneCodeSandbox requires bounded heap/result support, fresh execution state, a two-second evaluation deadline and sandbox close. There is no Python exec/eval fallback for generated code. PhoneCodingModel uses the existing verified text weights/worker in an on-demand authenticated loopback process, with a random endpoint alias/key and no proxy/redirect transport. Learning sessions serialize and stop their own model worker; voice/microphone/speech workers are separate and untouched.

CodingJobs admits at most two background jobs for the verified local owner, deduplicates identical in-progress requests, rechecks authority before writes, retains result/status and reports old-process jobs interrupted without automatic replay. Voice and typed handlers admit “Learn a coding skill to …”, report progress, execute a learned text function, improve it and restore the previous active version. Host-owned example tests are distinct from model-proposed natural-language test contracts; passing examples does not prove universal correctness. Generic fast conversational routing/automatic unknown-task detection is not changed in this checkpoint.

This layer updates Sora's learned executable modules, not the signed APK/native core. Full source patching, imported-skill acquisition and controlled core builds remain larger follow-up work. Phase 62 is implemented awaiting real phone qualification; do not equate mocked host runners or compilation with actual on-device execution.

## 2026-12-07 — Phase 63 self-improvement boundary

`self_improvement.py` is the explicit owner-admission layer above `coding_jobs.py`. It routes bounded learned modules to the tested engine and marks core/device/native/GitHub-install requests as `needs_staged_build`. Ordinary inability replies never invoke code generation. Trusted skill import and signed core-source mutation remain follow-up work.
