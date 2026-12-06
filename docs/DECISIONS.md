# Decisions

- **Documentation Structure**: Established standard set of documentation files (`PROJECT_BRIEF.md`, `ARCHITECTURE.md`, `ROADMAP.md`, etc.).
- **Baseline**: Continuing with base codebase (Miru) in `.` directory.
- **Phase 0**: Audit completed.
- **Phase 1A**: Python 3.11.18 provisional virtual environment established; isolated test baseline verified.
- **Phase 1B**: Isolated loopback smoke tester implemented and verified.
- **Phase 2A**: Welcome/login interface translated to English and rebranded to Sora (`templates/login.html`). Foreground development launcher lifecycle implemented.
- **Git Publishing Policy**: Restricted publishing exclusively to `origin` (`https://github.com/Emii31/Sora.git`). Upstream (`kiyotakali/Miru.git`) is strictly fetch-only with push disabled; local commits do not modify upstream.

- **Phase 4 offline voice input**: Use the optional Vosk runtime with an explicitly configured local model directory. Start with bounded, authenticated WAV uploads and transcript review before adding device capture or wake-word detection.

- **Phase 4 offline voice output**: Use a separately installed local Piper CLI and an explicit voice model path. The initial API synthesizes a caller-owned saved assistant reply on demand, through private temporary audio files that are cleaned after each request.

- **Phase 4 on-request camera**: Start with explicit single-frame submission and transient descriptions. Restrict frame inference to a configured loopback vision endpoint, with no route-level persistence or remote fallback.

- **Phase 6 shared memory**: Use one laptop-hosted account and its existing memory files as the canonical store. Pair the phone to that account. Defer replica management and merging independent local histories.

- **Phase 4 provisional voice choice**: Treat NeuTTS-2E's Sophie as the provisional expressive offline voice. The owner reported that it still sounds like a read line with an emotion applied and falls short of the natural delivery they want. Keep the speech provider configurable so the voice can be replaced later.

- **Phase 4 voice choice update**: The owner rejected the extended Sophie audition. Hold provider integration and use the instruction-directed Qwen VoiceDesign sample to evaluate natural delivery. The initial i5-7300U run also showed a substantial latency tradeoff.

- **Final Sora voice reference**: The owner approved the Qwen3-TTS VoiceDesign worry-to-relief take on 2026-11-17. Preserve its exact audio as the reference for future synthesis and compare changes against it. Model deployment and conversational latency are separate from the owner's final voice choice.

- **Phase 4.16 voice runtime**: Use the approved reference waveform with the CPU build of Qwen3-TTS 0.6B Base. Pre-encode the reference once, keep runtime files and weights outside Git, and select the voice with `SORA_QWEN_VOICE_DIR`. Its reference-driven delivery has no independent acting presets.

- **Current Sora voice reference and phone trial**: The owner selected Liquid Audio's default interleaved chat voice from the tone-comparison audition. Phase 4.25 verified that the Motorola Snapdragon SM6450 phone can run this model, with lower measured delays than the laptop. Treat phone inference as a candidate for the next live prototype. Continue evaluating real conversation latency and response quality before production integration.

- **Phase 4.26 live prototype**: Use a standalone terminal process with phone-local Liquid inference over a USB forward, local Vosk recognition and PipeWire capture/playback. Enter explicitly interrupts a turn. Keep the selected Liquid voice while validating context integration in the following phase. Verified model files stay in the phone's dedicated cache, and owned services stop when the terminal session closes.

- **Phase 4.27 voice context**: Compose replies using the configured loopback chat model and the active account's compact persona, identity, core memory and recent chat. Speak that text with the selected Liquid interleaved model through a private forced-text runner patch. Direct Liquid chat failed factual recall probes. Save completed exchanges in existing history; cancelled/failed exchanges are excluded. The installed Qwen chat model replaces the unavailable local `llama3` selection. This is a correctness integration, not a claim of two-second conversation latency or automatic long-term memory extraction.

- **Phase 4.28 latency controls**: Prefill the configured local chat model before listening, report startup separately, and shorten duplicated voice prompt instructions without cutting saved context budgets. Automatically use a smaller reserve only for short replies. Keep streaming as the default for longer speech; complete-audio buffering is opt-in with `--smooth-long-replies` because its measured start delay is too large for the default conversation path. Fixed buffer overrides remain available. The selected Liquid waveform and model are unchanged; two-second conversation and universally smooth streaming remain unverified.

- **Phase 4.29 experimental streaming**: Keep sentence streaming opt-in. A bounded producer/consumer pipeline starts speech before the local brain completes and saves only fully completed turns. It improves controlled start times but can increase duration, change cadence and possibly repeat audio, so whole-reply mode remains the default. A private native reset now clears audio modality/PCM after interruption, verified by cancellation/recovery. Continuous speech context and conversational conditioning require further investigation before promotion.

- **Phase 4.30 continuous speech context**: Add an optional single-session text feed rather than resetting the speech model per sentence. Incremental and whole-context audio matched byte-for-byte in the tested fixtures, with earlier starts and shorter completion than the matched baseline. Preserve the default until listening and real continuity checks pass. Use only complete stable token prefixes, explicit finalization, bounded input and owner-session cancellation; tolerate brief native cleanup lag through bounded HTTP-409 retry. Real-time playback and recognition remain unresolved.

- **Phase 4.31 playback diagnostics**: Use captured virtual monitor PCM and reference waveform alignment to verify added playback time. Treat pipe estimates separately and report inconclusive captures explicitly. Full buffering is a useful control with a substantial startup cost. Prioritize synthesis throughput over a new buffer default.

- **Phase 4.32 CPU profiles**: Keep alternate affinity and thread counts available to the benchmark. Compare identical PCM and require repeatable throughput and monitor continuity before adopting a profile for conversation.

- **Phase 4.33 stock voice audition**: Piper Amy Low passed the laptop speech speed checks at factory settings. Keep her as an audition candidate pending the owner's listening review. The complete turn's dominant delay now comes from the local chat model in the measured alternate path.

- **Phase 4.34 voice audition** The owner rejected Piper Amy Low's delivery. Stock KittenTTS 2 is a listening candidate only. Its measured runtime on the laptop rules it out for live use.

- **Phase 4.42 phone speech**: Keep Gwen’s stock weights and delivery controls. Use a 256-frame chunk ceiling and prime short and longer synthesis before accepting a request. Keep the USB worker experimental until a microphone-to-speaker check verifies complete conversational latency and playback continuity.

- **Phase 4.45 voice selection**: The owner approved the full Liquid conversation reel. Its exact playback audio is the reference for delivery across moods. The Gwen and Supertonic trials did not meet the owner’s delivery preference. Voice quality is approved for the reference and live performance remains a separate acceptance check.

- **Phase 4.46 performance**: Keep the approved Liquid reel. The stock Motorola runner missed the speed target even with complete text input. The tested KleidiAI build returned invalid speech and is ruled out for this runner.

- **Phase 4.49 Sopro integration**: Keep Sopro an explicit terminal option using the approved Liquid reference. One-turn microphone and speaker wiring is verified. Promotion depends on accurate recognition, reliable endpointing and acceptable full-turn latency.

- **Phase 4.55 Motorola voice quality baseline**: The owner approved the three on-device Sopro LiteRT readings. Use the exact audition build, reference and seed sequence as the comparison baseline for phone optimization. Accept slower laptop delivery. The first-PCM wait on the Motorola remains 12.11–15.76 seconds and live speed is unverified.

- **Phase 4.56 Motorola acceleration**: Keep the approved LiteRT build as the listening reference. Native ARM streaming is a faster experimental candidate with identical generated PCM in its two- and three-thread tests. Approval requires listening on the phone and a measured live turn.

- **Phase 4.57 native Motorola listening check**: The owner reported “Same feel” for the measured native live reply. Preserve the reference and native synthesis settings for latency work. The abbreviated chat prompt remains experimental because its median gain was small. The live route needs faster input handling and more accurate recognition.

- **Phase 4.58 speech input**: Retain the 1,200 ms pause for the experiment because shorter settings clipped a hesitation. Treat the reduced-context Whisper recognizer as a candidate following its correct live test. Keep production settings and the approved synthesis path while testing latency.

- **Phase 4.59 reply preparation**: Keep early reply preparation experimental. Require an exact final transcript and context match, discard the draft on resumed speech and wait for finalization before synthesis or persistence. Profile the approved native voice startup before selecting another latency optimization.

- **Phase 4.60 native synthesis profiling**: Preserve the approved Sopro configuration. Evaluate improvements in the first acoustic stage with multiple fixed lines and exact PCM parity before measuring any candidate on the speaker.

- **Phase 4.61 acoustic startup**: Keep the graph cache out of the voice path. Treat faster-core scheduling as a Motorola-only experimental profile pending playback continuity and full-turn verification.

- **Phase 4.62 Motorola playback**: Keep priming and the 0.75-second buffer as an experimental continuity configuration. The two synthetic recordings had zero reported underruns but cover only one sentence. Work on earlier safe delivery of a full sentence while preserving the approved voice and verifying playback.

- **Phase 4.63 sentence delivery**: Keep whole-reply Sopro synthesis as the default. Independent synthesis calls shortened speaker onset but introduced underruns at sentence boundaries. Keep the sentence scheduler experimental and prioritize reducing complete-reply preparation time.

- **Phase 4.64 local Qwen threads**: Treat four threads as an experimental setting for this laptop's native Ollama voice route. Keep one Sopro request per reply and verify sustained multiturn behavior before enabling the profile by default.

- **Phase 4.65 Ollama opt-in**: Expose native Ollama thread selection only through the terminal voice flag for a direct local connection. Keep the default chat protocol and whole-reply Sopro delivery. Measure later-turn context costs before changing conversation defaults.

- **Phase 4.66 voice latency**: Stop incremental tuning of the current three-model pipeline for the two-second target. Keep the owner-approved voice available. Any separate offline architecture needs both an on-phone timing pass and owner acceptance of the delivery.

- **Phase 4.67 LFM3 screen**: Reject the tested LFM3-Audio Q4_0 CPU pairing for live Motorola use. Use speech-level PCM and continuous delivery as speed gates before asking the owner to evaluate another voice.

- **Phase 6.2 pairing**: Use a single-use five-minute code to issue a separately revocable scoped phone credential for the existing laptop account. Keep the canonical data on the laptop. Verify the private Wi-Fi transport before personal use.

- **Phase 6.3 private transport**: Serve owner operations on loopback and restrict the private Wi-Fi HTTPS listener to pairing and scoped phone APIs. Keep the canonical account on the laptop. Verify persistent trust and credential storage before daily Android use.

- **Phase 6.4 Android trust**: Keep the scoped private profile native, with an owner-supplied per-origin CA and Android Keystore encryption. Use the native client for the eventual pairing entry point.

- **Phase 6.5 Android certificate import**: Compare the supplied CA to the SHA-256 fingerprint obtained independently from the laptop before redeeming a code. Keep the certificate import native and leave the Android picker and entry form for the app stage.

- **Phase 7.1 personal notes**: Store explicit notes separately from conversation memory in the laptop account directory. The paired phone can create, list and read notes under its existing scoped credential.

- **Phase 7.2 notes revisions**: Require the last-read note revision for edits and deletions. A stale mutation returns a conflict and the client reloads it before retrying.

- **Phase 7.3 note commands**: Route only the explicit `/note` prefix to local note operations. Return results directly and keep them out of chat history and model context.

- **Phase 7.4 phone drafts**: The laptop owner prepares a review draft for a specific paired device. Keep drafts in the private server process for up to five minutes of retrieval and require a separate user action on the phone for telephony.

- **Phase 7.5 native drafts**: Use the saved Android pairing profile for retrieval and dismissal. Expired draft responses preserve pairing and an authenticated revocation response clears it.

- **Phase 7.6 draft commands**: Use explicit loopback-only owner commands to prepare drafts for a selected device. Keep the commands and draft contents outside ordinary chat history and model requests.

- **Phase 8.1 skill proposals**: Propose validated capability settings as local account data. Require explicit laptop owner approval of an immutable version before invocation. Start with a bounded checklist formatter and keep skill data outside the built-in Python registry.

- **Phase 8.2 proposal versions**: Store a canonical digest and immutable version of each proposal in the local account. Restrict submission and retrieval to the laptop owner and return the existing version on an identical retry.

- **Phase 8.3 exact-version approval**: Store one immutable approval record for the exact reviewed version and digest. Approving a proposal records consent and leaves execution deferred.

- **Phase 8.4 explicit invocation**: Resolve the exact approved version and digest on each laptop-owner request. Format only the supplied text and return the output without storing the run.

- **Phase 8.5 skill controls**: Keep a revisioned control history independent of proposals and approvals. Disablement applies to the whole skill and restoration selects one previously approved version.

- **Phase 8.6 owner CLI**: Use the local launcher credential for the existing skills API over loopback. Keep explicit version, digest and revision arguments and require confirmation for approval or control changes.

- **Phase 8.7 phone-first**: Prioritize standalone daily use on the Motorola. Keep the current laptop-hosted data path available while verifying on-device storage and voice separately. Skill previews use fixed synthetic text and never change approval.

- **Phone-first phase 1 notes**: Use the embedded Android backend and app-private account directory as the standalone storage baseline. Verify production packaging before treating the test APK as a deployable app.

- **Phone-first phase 2 build**: Use a matching host Python 3.12 for the embedded Android build. Make Cubism wallpaper conditional on its SDK and keep SSH server provisioning on the laptop.

- **Phone-first phase 3 chat**: Use the verified Qwen phone-local app route as the timing baseline. Evaluate completed-turn scheduling before adding recognition or speech to the app.

- **Phone-first phase 4 chat scheduling**: Accept an explicit completed-turn signal on authenticated embedded Android local chat. Keep normal chat batching and use the completed-turn path as the input to subsequent phone voice timing.

- **Phone-first phase 5 voice measurement**: Use the approved Sopro voice with the embedded app's real reply and history for the measured phone-only path. Evaluate voice-specific reply length and speaker continuity before promoting the path to live use.

- **Phone-first phase 6 reply style**: Expose conversational speech copy as an explicit option on local completed Android chat. The style comparison does not establish a latency improvement. Use explicit push-to-talk release to measure and remove the fixed endpoint wait next.

- **Phone-first phase 7 capture**: Use an explicit button release to start processing in the prototype. A successful speaker reply verifies the route. Require adequate live phrase accuracy before promoting the control.

- **Phone-first phase 8 recognition**: Keep Tiny for the phone voice path after both recognizers tied on the three live phrases. Tiny was faster and matched all three prerecorded controls.

- **Phone-first phase 9 warmup**: Prime the voice prompt on explicit Android voice entry using the existing local fast chat path. Keep warmup out of chat history and measure its time separately.

- **Phone-first phase 10 voice screen**: Trigger warmup when the Android debug voice screen opens and permit capture while the prompt is preparing. Keep the debug runner isolated until Android owns the voice runtime lifecycle.

- **Phone-first phase 11 runtime ownership**: Start the Qwen, Whisper and Sopro runtime from the Android voice screen and terminate it on exit. Keep the native debug bundle optional, keep model bytes in private app storage, and leave app-managed provisioning for the next phase.

- **Phone-first phase 12 model setup**: Use a user-selected offline archive with pinned model checksums. Prime one Sopro request silently on screen startup.

- **Phone-first phase 16 daily use**: At the owner's direction, pause voice speed experiments and prioritize reliable startup, microphone controls, saved conversation and recovery in the phone app.

## 2026-11-29 — Return to backend-first work

The owner reaffirmed that app design belongs at the end and authorized continuous backend progress. Keep the qualified phone voice prototype unchanged. Prioritize durable account memory, correction safety and pending-work recovery before independent-replica synchronization. Core-block clearing is scoped and must not be presented as global forgetting.

## 2026-11-29 — Independent core-memory replicas

Owner requested backend progress together as a batch. Implemented phases 22–24 without app design changes. Use independent account-local causal replicas, explicit peer approval, retained tombstones and reviewed conflicts. Do not enable the older PostgreSQL whole-file overwrite sync for this path. First scope is core human/persona only; other data need explicit adapters. Portable exchange is owner-initiated through loopback APIs, with no copied credentials and no automatically exposed listener. Replica IDs map approved copies; they are not sender signatures.

## 2026-11-29 — Backend phase 25 dataset scope

Keep the existing account replica identity and peer approvals across typed datasets; do not copy whole account folders. Preserve notes UUIDs/created_at with local SQL revisions, pair slot catalogs with their main text, and pair structured journals with their Markdown twins. Regenerate derived indexes. Use bounded snapshot-checked pages and resumable imports. Reject unsupported legacy slot paths or linked paths instead of silently rewriting data. Automatic transport, legacy migration, global forgetting and final app integration remain separate milestones.

## 2026-11-29 — Explicit scoped replica transport

Normal phone pairing does not automatically grant replica transfer. The owner binds a specific paired device, independent replica ID and selected memory datasets. Pin the receiver identity so resets require deliberate rebinding. Keep local owner credentials on loopback; use the scoped phone token only over verified private HTTPS to the fixed origin, with no redirects or certificate bypass. Keep both stores independently usable and conflicts explicit. Do not enable a listener/daemon or change the installed phone app as part of backend qualification.

## 2026-11-30 — Enrollment without manual credential editing

Use a five-minute invitation for a named replica and explicit datasets. New enrollment credentials are transport-only, avoiding accidental legacy API access from a limited sync grant. Require independent owner CA fingerprint verification, verified TLS and private atomic output. Preserve pending credentials for resume and refuse existing-file replacement. Creating/verifying a profile does not synchronize memory or start a listener/daemon. Native Keystore/UI integration and controlled recurring reconnect behavior remain later work.

## 2026-11-30 — Foreground reconnect control

Keep synchronization explicitly invoked: one attempt by default, at most five, with bounded delays. Retry only classified temporary transport failures; revocation, TLS/identity errors and malformed/protocol responses require review. Use a private per-profile POSIX lock and atomic content-free status snapshot. Do not auto-enroll, renew credentials, resolve conflicts or enable a service. A snapshot is historical; abnormal termination may leave a stale running state. Native scheduling, encrypted profiles and physical phone/LAN verification remain deferred.

## 2026-11-30 — Reliable reminder backend before app integration

Use explicit IANA timezones and reject nonexistent or ambiguous local times without silently choosing a DST occurrence. Keep delivery schedules separate from commitment Markdown; optionally link existing unfinished task IDs without creating duplicate tasks. Preserve pending work across restart with transactional leases, stable delivery IDs and idempotent acknowledgements. Delivery is at least once: a future native consumer must deduplicate displayed IDs. Keep phone scheduling/notification permissions and Android timezone packaging validation in the native integration stage. Do not start another laptop daemon or redesign the app for this backend phase.

## 2026-11-30 — Phone-local reminder consumption

Reuse the existing owner-enabled Android companion service instead of adding a second service. Restrict this consumer to the embedded numeric-loopback backend so it does not depend on the laptop or send credentials to remote hosts. Persist receipt IDs per account, post before acknowledging and keep denied-permission work pending. Use the existing notification permission independently of screen capture. Keep force-stop/reboot wake behavior, physical Motorola notification verification and final app design separate. Preserve the approved voice installation.

## 2026-12-01 — Bounded useful skill capability

Extend the existing reviewed declarative skill framework with saving a checklist as a personal note. Exact version/digest, owner-local authority and disable/selection controls remain required. Commit note and invocation together; replay never overwrites owner changes. Keep code import, automatic approval and arbitrary execution outside this capability.

## 2026-12-01 — Explicit skill invocation before UI integration

Share execution logic between the owner API and explicit chat commands. Require the same local owner authority even though ordinary chat accepts paired credentials. Keep approval/control in the existing owner review path and never interpret a conversational request as approval.

## 2026-12-01 — Agent proposals retain transport authority and owner review

Expose fixed declarative discovery/proposal tools without execution or approval tools. A local account ID alone is insufficient authority: capture verified direct-loopback full-owner bearer provenance at request entry and require every batched message to share it. Clear worker authority on context restoration and recheck active account status at invocation. Duplicate proposals preserve owner decisions; unsupported capabilities require future implementation rather than invented downloads or self-modifying code.

## 2026-12-02 — Compact drafting instead of weakening contracts

Keep the Phase 34 full-agent context/time-budget failure visible. Add an explicit owner-only skill draft command using the existing selected local chat model and a short dedicated prompt. Owner chooses one supported capability; capability-specific JSON constraints and the existing proposal validator both enforce it. Never silently substitute checklists for unsupported actions, relax approval or install code. Validate the actual cached client's loopback destination before sending request text. Ordinary conversation/fast mode remain unchanged.

## 2026-12-02 — Phone-local communication handoff

Keep legacy paired-laptop drafts compatible, but use a separate account-local durable store for the primary phone. Require an exact international number and exact SMS text, immutable preview digest, explicit owner confirmation and a short expiry. Release the descriptor at most once; if the response or native launch is lost, require a fresh reviewed request rather than repeat a potentially opened composer. Never label release as communication sent. Native handling will open only the dialer or SMS composer after visible owner review, without automatic calling/sending.

## 2026-12-02 — Native review without final app redesign

Use a small notification-only system dialog for functional confirmation, not a new final web/app design. Do not add automatic communication permissions or a second background service. Keep recipient/body out of notification extras and use the phone-local account at tap time. Intercept all outgoing dialer/SMS intents in the disposable physical test so qualification cannot call or message a real person. Preserve the approved voice package and test only fresh disposable app installations.

## 2026-12-02 — Selected contacts before address-book integration

Keep a small owner-selected contact subset with explicit confirmation rather than automatically reading/synchronizing a full phone address book. Use exact Unicode-normalized names and explicit aliases, not fuzzy guessing; agent preparation requires one current match and its exact ID/revision. Ambiguity requires explicit owner selection. Contacts and their full target numbers are not automatically injected into memory or replicated. Additive phone-preview labels preserve old digests when empty and are immutable snapshots; later directory edits do not silently retarget pending requests. Native contact selection and label rendering are a later integration phase, with no real contact access authorized by this implementation.

## 2026-12-02 — Explicit selected-row import and honest window-protection limitation

Require direct phone-local owner authority before reading exactly the OS-selected phone row, then separate editable owner review before saving. No READ_CONTACTS, bulk provider access, silent imports or country guessing. An optional alias is explicit. Carry immutable recipient-name snapshots into the existing exact-number review rather than resolving again at release. Test only a synthetic provider with real picker/dialer intercepted. Production requests FLAG_SECURE, but the Motorola does not retain it; keep a separate strict failing diagnostic and do not claim screenshot protection. This extra defense does not replace or waive any consent/account/save/release gate. No device setting changes to force it.

## 2026-12-02 — Native encrypted peer state without plaintext staging

Preserve existing CLI enrollment/profile workflows and the original native pairing key/file. The new internal PhoneMemorySync adapter binds its owner-loopback client and separate no-backup AES-GCM store/key to the complete active local profile. Verify the live local owner bearer before decryption; recheck account/session between operations. Keep CA/scoped credential/pending enrollment together in encrypted state and use the existing TLS transport with in-memory cadata. Save pending state before peer verification/trust; resume with the same credential instead of redeeming again. One explicit sync attempt, no worker/service/timer or WebView exposure. Local profile deletion is separate from remote credential revocation and replica trust removal. Validate encryption and protocol separately, then qualify the complete phone path before promotion. No hardware-backed/StrongBox or full-phone encryption claim follows from non-exportability alone.

## 2026-12-02 — Phone-only delivery takes precedence

The owner does not need Wi-Fi, multiple devices or desktop integration now. Defer those tracks until standalone phone use is ready. Preserve phase 44 as an incomplete separate branch instead of discarding work or promoting its new controls to active main. Existing optional sync code remains inactive. Prioritize durable/reviewable phone memory, local tasks and daily reliability using the approved voice unchanged. Do not resume the old sync foreground/cable request on a later connection message. USB is needed only for development when applicable. Final app visual design remains at the end.

## 2026-12-03 — Exact phone memory edits before daily-app promotion

Reuse the existing revision-checked core API and phone Memory entry. Preserve text without trimming; count Unicode codepoints as Python does. On conflict/error retain draft and revision; only explicit review of current saved content can update its baseline. Empty Save and Clear both require selected-block confirmation. Closing/leaving discards unsaved edits; account changes invalidate the view/client. Do not conflate core clearing with global forgetting. Qualify in fresh test apps first, then prepare the daily phone update with same identity/signing and preserved approved voice/model/data; no uninstall or silent voice replacement.

## 2026-12-03 — Real dictation validates task integration

Do not equate syntactically valid prompts/API tests or spoken model acknowledgements with executed tasks. Preserve exact task status and verify real task IDs/store behavior. Use one owner-consented private recording for matched recognition diagnosis when needed, then delete audio/detailed transcripts. Keep the measured current recognizer when it already decodes correctly; repair parser field punctuation instead of more blind model changes. Preserve the approved speaking voice and proceed to useful owner-controlled background reminders after the real save/read acceptance.

## 2026-12-03 — Owner-enabled reminder wake instead of voice-screen polling

Reuse the existing foreground service with a separate explicit local-only mode. Require Android notification and exact-alarm access and owner activation; do not grant either on the daily package through ADB. Keep reminder titles/tokens out of wake intents and metadata, preserve account/session and delivery-receipt checks, and limit wake-lock duration. Re-arm UTC deadlines after unlock/time change without claiming pre-unlock, force-stop, reboot or deep-idle guarantees. Do not register package-replacement auto-start: the guarded updater must verify unchanged private data before launch. Final visual design, peer services and voice tuning stay deferred.

Qualify cold recovery in a standalone guarded disposable host because finishing Android instrumentation tears down its target process and invalidates that test setup. Kill only the exact verified disposable UID/PID; inspect its exact synthetic notification key, then verify delivered/cancelled states, receipt and credential invalidation. No full personal notification dump, owner permission grants, global idle changes or voice-model startup. Build the daily update with the original native/model bytes and a verified private backup before installation.

## 2026-12-03 — Spoken preparation stays separate from communication review

Make the existing exact saved-contact draft workflow reachable through bounded speech and a functional Phone requests entry. Never accept spoken approval/release or guess dictated phone numbers. Reject ambiguous names/message boundaries before creation; preserve the exact SMS body and existing snapshot/revision checks. Only the owner's existing native review can release a descriptor, and the Android dialer/composer still requires Call/Send. Do not add phone polling to the reminder-only service or scan a real address book. Tests use synthetic saved contacts and intercepted outgoing intents. Real owner contact selection is a manual acceptance boundary; no real call/message is needed for acceptance. Keep approved voice and final app design unchanged.

## 2026-12-04 — Separate wake readiness from speech capability

The Motorola's on-device service/offline-English metadata is available without recording or granting a microphone permission. This proves capability advertisement only. Do not implement an always-restarting platform SpeechRecognizer loop: Android documents that API as unsuitable for continuous recognition. Reuse/audit the existing local Vosk wake grammar/model before new training, retain the accepted utterance recognizer and speaking voice, and qualify wake behavior with synthetic audio first. Any real hands-free microphone mode must be explicitly owner-enabled with lifecycle/stop and background constraints addressed; no default-assistant, cloud, model-download or daily-app change in this assessment.

## 2026-12-04 — Qualify wake separately; foreground lifecycle first

Existing Vosk model/grammar passed 13 phone synthetic cases at well below realtime decode cost without touching the daily app. Use that measured component for an explicit foreground-only integration before any background microphone service. Retain accepted Small utterance recognition/Sopro output, pause wake during replies, and stop on leaving/account/permission changes. New wake natives/models must be supplemental and reviewed, preserving all existing approved binary/model bytes; never silently relax updater preservation. Synthetic throughput/PSS is not an all-day battery or real-speaker acceptance claim.

## 2026-12-04 — Foreground wake owns a separate bounded microphone session

Wake requires explicit Enable and active foreground owner session; do not persist or auto-enable it. Pause/close capture before submitting original bounded PCM through the approved utterance bridge, resume only after successful reply or no-speech result, and stop on navigation/session/permission/audio-call failure. Vosk command text is endpoint evidence only, never task input. Public wake model and Vosk/JNA are supplemental opt-in debug assets; reviewed addition hashes cannot authorize any replacement of existing voice/native/model bytes. All-day/screen-off microphone and battery are separate unqualified work.

## 2026-12-04 — Diagnose failed wake with one consented matched sample

Synthetic wake success cannot substitute for owner live acceptance. Retain a manually controlled clip only with explicit consent, replay locally on the actual phone decoder, and delete the diagnostic recording/transcripts after comparison. The measured pronunciation repair adds one exact phonetic variant, not generic confuser acceptance. Signal readiness only after actual recording starts; use visible wake acknowledgement plus a stronger system-respecting cue and transcript-free lifecycle events. Do not infer that every absent vibration was caused by decoding, or weaken updater/voice preservation.

## 2026-12-04 — Reuse the supplied functioning custom classifier before retraining

Owner says their provided model already recognized their voice. Preserve its saved 0.3 threshold for an isolated live check, and measure actual phone behavior before changing sensitivity or collecting training data. Tiny synthetic score separation at .8 does not justify silently replacing a known working setting. Share the verified PCM feature pipeline between numerical test and live checker; keep the checker fresh, offline by Android permission, owner-started, bounded and separate from daily voice/tasks. No recording retention or all-day battery claim.

## 2026-12-04 — Reviewed custom additions and quiescent backups

Carry the accepted classifier and original .3 threshold into the existing bounded foreground conversation loop, without altering utterance ASR, synthesis, tasks or account checks. Latch one conversation per accepted wake until reply/no-speech rearm. New ORT pair/custom pack needs an explicit independent hash allowance and cannot combine with other replacement allowances; every current native/model byte stays protected. Before backup, require the approved voice Activity foreground, close workers through normal lifecycle, then force-stop only that package and verify its exact UID empty. Refuse uncertainty without arbitrary process killing or weaker checks. Foreground refusal must not reopen Sora over another app. Previous backup failure cause remains unproven until actual guarded deployment succeeds.

## 2026-12-04 — Separate real singing from approved speech

Owner confirmed wake/reply success and clarified that the song request was spoken. Treat singing as a separate unimplemented capability rather than changing the accepted speech voice, calling spoken lyrics a song, or reopening voice auditions. Keep this milestone scoped to actual foreground wake/conversation acceptance; background use needs its own explicit microphone lifecycle and device qualification. Preserve paused reminders independently.
## 2026-12-04 — Bounded background microphone qualification before all-day claims

Start only from an explicit visible owner control, with microphone/visible-notification access already allowed by the owner. Use a separate non-exported microphone foreground service, ephemeral one-use admission, immutable Stop action and 15-minute test limit. Do not persist enablement, restart at boot/process recreation, grant permissions through ADB or enable paused reminders. Keep native voice ownership exclusive across Activity/service shutdown, preserve all approved models/natives, and qualify screen-off wake/reply/Stop on the actual phone before claiming background readiness. All-day battery and real singing remain separate work.
## 2026-12-04 — Explicit duration and non-content endurance evidence

Offer only 15/60-minute owner choices, retain the 15-minute default call and bind duration to the private pending admission, not intent extras. No saved enable flag, unlimited mode or automatic renewal. Keep accepted speaking/wake assets unchanged. Cache only a last controlled-stop numeric summary; charging/unknown power invalidates device-drain calculations, and whole-device samples are not isolated Sora power or an all-day estimate. Detect report freshness and check live service state independently. Longer real-device endurance remains distinct from a brief extended-mode acceptance.


## 2026-12-05 — One-time explicit backup retention approval

Owner approved exact seven older verified archive payload deletions from the recorded plan, retaining the newest three verified payloads and all metadata. This is not a general retention policy or future deletion authorization. Two incomplete-attempt archives outside the plan remain untouched. Require a new verified private backup before repair installation.


## 2026-12-05 — Repair capture before replacing accepted voice components

Preserve every approved native/model byte in the daily repair. Use bounded signal preparation and independent acoustic evidence to pass candidate audio to the authoritative recognizer; do not use endpoint text as task input. Return explicit retry feedback instead of silently discarding a post-wake capture. Prewarm authenticated local chat before ready-to-listen. Keep measured smaller Whisper contexts diagnostic-only until separately reviewed; do not weaken the updater or conflate ASR microbenchmarks with live conversation readiness.


## 2026-12-06 — Exact recognition-worker exception after actual-phone qualification

To address the authorized reply-speed repair, permit only an explicit separately reviewed replacement of libvoice_asr.so, bound to both complete APK digests, both worker digests and the unchanged full model manifest. Preserve every other native/model/wake byte and package/signer/data/backup checks; reject combined exceptions. Default validation still refuses every replacement. The 256-floor worker keeps the same Small recognition weights and every synthesis byte, reproduced from cached Whisper 1.8.5 libraries and qualified on 28 generated inputs plus the earlier consented short-context diagnosis. Remaining eight fixture word errors and pending live human acceptance must remain explicit. No generic ignore-hash flag or alternate voice.


## 2026-12-06 — Continue independent phone capabilities while owner acceptance waits

Owner explicitly requests sequential unattended phases. Preserve Phase 55 live acceptance as pending while adding functional supported-skill controls, not a final app redesign. Keep sample preview/approval/control separate from input execution and never approve or install code automatically. Respect keyguard: locked phones refuse foreground review qualification before install; explicit synthetic client-only checks may run without UI. The existing Motorola FLAG_SECURE limitation is unchanged; requesting it is not evidence of screenshot protection.


## 2026-12-06 — Save retry identity before any note execution

Keep exact input and UUID in one app-private atomic record per local profile before network execution, with account checks and compare-before-discard. Reuse the existing server note ledger; do not silently generate new IDs after uncertain responses or overwrite owner edits. Cache only a bounded receipt and describe it as a historical result. Preview formatting is side-effect-free and separate from explicit confirmation. A warned local discard cannot claim server cancellation or undo. Do not weaken selected/disabled gates just to replay an older run.


## 2026-12-06 — Voice prepares skills; explicit review retains execution authority

Allow supported checklist proposal preparation and listing through completed voice turns without model inference or code installation. Canonical metadata retries reuse the same proposal. Keep approval and execution in explicit reviewed controls, preserve earlier note/phone/reminder dispatch priority and do not claim general autonomous skill learning. Prepare a combined UI qualification and daily candidate while the phone is locked; never bypass keyguard or promote unqualified controls.


## 2026-12-06 — Explicit spoken reminder title authority

An explicit cancel-by-title voice command may cancel only one exact uniquely matched account-local reminder inside a single immediate transaction. Do not fuzzy-match speech or silently select a duplicate, including finished-history duplicates; owner uses existing Reminders controls for ambiguity. Consider terminal ASR punctuation as an alternative only when it does not create a second match. Preserve delivered/lease/revision behavior, native paused state and separate typed chat behavior. Owner accepted two actual post-update conversation turns as clear and prompt; this is not a measured all-day latency guarantee.


## 2026-12-06 — Owner redirects work to genuine coding/self-improvement

Stop extending checklist templates/tiny manual acceptance slices as a substitute for code generation. Implement one coherent code → external tests → automatic repair → version → activation/rollback workflow and natural owner request path. Reserve human interaction for actual hardware/permission/important acceptance needs; the earlier reminder roundtrip is deferred by owner steering and does not block coding work.

Choose the stable AndroidX JavaScriptEngine 1.1.1 out-of-process runtime and raise the build's minimum SDK to 26 as required by that library; the target Motorola was previously measured at SDK 37. Do not force an unsafe manifest override or execute generated Python under the owner UID. Keep all approved voice/ASR/wake libraries and weights frozen. Pure bounded task-module updates may activate after tests on an explicit owner learning request. They cannot grant OS permissions or silently rewrite signed/native app code.

Model-proposed examples are labelled as proposed, never called owner-confirmed. Failed candidates cannot replace working code; conflicting old/new expected outputs stop for contract review. Rollback restores a previous active version rather than an arbitrary unselected candidate. Jobs acknowledge admission, not successful learning, and historical completion receipts do not assert the same version remains selected forever.
