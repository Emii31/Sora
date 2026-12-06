# Roadmap

- **Phase 0**: Workspace/Audit (Completed)
- **Phase 1**: Reproducible Arch baseline (Completed)
- **Phase 2**: English/Sora branding (Completed)
- **Phase 3**: Unified provider and local-inference benchmark (Phases 3.1, 3.1A, 3.1B, and 3.2 Shared Provider Configuration and Automatic Model Selection Completed & Verified)
- **Phase 4**: Voice/personality/on-request camera (4.1–4.7 cover transcription, synthesis, an offline voice turn, speech delivery presets, submitted-clip wake detection, and the camera frame API verified with local Moondream. 4.8 audited personality context and reran the offline voice chain. 4.9 added bounded core memory to fast chat. 4.10 refined the bundled persona. 4.11 generated Piper samples. 4.12 tested an expressive offline model. 4.12A auditioned three female voices. 4.13 auditioned Supertonic 3. 4.14 compared NeuTTS-2E emotions. 4.15 auditioned a continuous, instruction-directed Qwen VoiceDesign take. 4.16 connected that approved reference to the local speech backend. Device capture checks remain pending.)
- **Phase 5**: 3D avatar/island interface (Deferred to the app stage at the owner's request.)
- **Phase 6**: Android/shared memory (6.1 audited the backend. 6.2 verified independent pairing and recall over USB. 6.3 verified the same flow over private Wi-Fi HTTPS. 6.4 verified native Android trust and credential storage. 6.5 verified owner fingerprint checks for Android certificate import. 6.6 verified the laptop command for issuing codes, listing phones and revoking access. Ordinary app integration remains.)
- **Phase 7**: Device tools/tasks (7.1 verified creating and reading personal notes on the laptop and paired Motorola. 7.2 verified revision-checked edits and deletes. 7.3 verified explicit note commands through chat. 7.4 verified phone-specific call and SMS review drafts. 7.5 verified native Android retrieval and dismissal. 7.6 verified laptop chat commands for preparing drafts. App integration remains.)
- **Phase 8**: Controlled skill learning and self-improvement (8.1 audited current tools and designed owner review. 8.2 verified the local proposal schema and store. 8.3 verified exact-version owner approval. 8.4 verified explicit checklist invocation. 8.5 verified disablement and restoration of an approved version. 8.6 verified the owner CLI. 8.7 verified synthetic previews and set the phone-first direction.)

## Phone-first delivery

The Motorola is the primary device. Phone-first phase 1 verified embedded Android notes and app-private persistence in a disposable build with the laptop backend disconnected. Phone-first phase 2 built the full Android app with Python 3.12 and reverified note persistence on the Motorola. Phone-first phase 3 measured real Android-local chat with a 3.84-second median to a saved reply. Phone-first phase 4 verified that explicit completed-turn scheduling removes about 1.46 seconds of median delay in matched short-text tests. Phone-first phase 5 replayed five utterances through the embedded app and approved Sopro voice with a median of 8.02 seconds to the speaker. Phone-first phase 6 added an opt-in spoken reply prompt and verified ten paired replays. The spoken prompt showed no meaningful onset improvement. Phone-first phase 7 measured the live push-to-talk path at 4.54 seconds after release on the Motorola. Phone-first phase 8 compared two local recognizers on three live phrases and kept Tiny. Phone-first phase 9 verified first-reply prompt warmup on the phone. Phone-first phase 10 connected warmup to the Android debug voice screen and verified early capture and one live reply. Phone-first phase 11 verified app-owned voice workers on startup, screen exit and force-stop. Next is app-managed model setup and a cable-disconnected run. Account migration remains pending. The laptop remains an optional companion.

## Unresolved Design Issues (Phase 1+)
- Wayland desktop overlay/capture support (Major blocker for Linux desktop pet).
- Project-local Python 3.12 versus testing newer Python (currently using 3.14.9).
- Missing third-party avatar assets.

## Current backend checkpoint — 2026-11-20

Phase 4 continues. Later auditions selected the Liquid interleaved voice for the terminal prototype. Phases 4.26–4.28 connected live capture, persona/memory, startup warmup and latency controls. Phase 4.29 tested optional sentence resets but found quality/completion regressions. Phase 4.30 added optional continuous speech context and verified waveform parity, earlier starts, memory and recovery. These are terminal/backend changes; existing app speech routes and the app/3D-avatar stage remain separate.

Next proposed work is Phase 4.31, measuring actual playback continuity and phone throughput before promoting a voice mode. Do not jump to Phase 5 or resume Phase 6 without the owner's instruction. Consistent two-second conversation, reliable recognition, natural barge-in and owner approval of delivery remain open. The active project environment is the existing Python 3.11.18 virtual environment; the older system-interpreter note above is not a requirement to replace it.

Phase 4.31 added calibrated digital playback capture and phone profiling. The measured speech generator ran below playback speed. The next backend experiment is inference throughput on the selected voice, followed by repeat digital continuity checks.

Phase 4.32 compared CPU placement and thread count using identical synthetic speech. Android changed some requested masks despite periodic reapplication. Throughput work should distinguish time in the native backbone from time in audio decoding and vocoding before changing the terminal's defaults.

Phase 4.33 separated Liquid's native stages and measured stock offline alternatives. Piper Amy Low has verified speech throughput on the laptop. Owner review and full conversation latency remain separate checkpoints.

Phone-first phase 12 verified local model import and a Motorola voice reply with the USB cable disconnected. The remaining latency work includes tracing the exact response stages on live turns.

## Active backend plan — 2026-11-29

This checkpoint supersedes earlier next-step suggestions above; those remain historical. Backend phase 19 verifies revision-checked memory correction, atomic storage and protection against stale background output. Next: phase 20 durable pending-memory processing and restart recovery, then qualify independent phone/laptop memory synchronization. The Motorola remains primary; app design, 3D/avatar, island and final packaging remain deferred. Approved voice settings are held unchanged.

Backend phase 20 completed account-local pending work durability and explicit failed-work retry. Next backend phase 21 addresses accumulated persona-state loss on failure and concurrent arrivals, then qualify independent-replica synchronization. Final app work remains deferred.

Backend phase 21 preserves failed persona work and newer arrivals with persisted retry backoff. Phases 19–21 are tested in the source backend; installed Android deployment is deferred with app integration. Next backend milestone is independent account-memory synchronization qualification. Publication is currently pending usable GitHub HTTPS authentication.

## Backend synchronization checkpoint — 2026-11-29

Phases 22–24 implement offline core-memory replica exchange and qualify it across real disposable HTTP processes. Current scope is human/persona, not complete account synchronization. Next backend adapter work covers archival slots, notes and journal; device transport, installed Android integration and app design remain deferred. Qualified voice settings stay unchanged.

## Backend phase 25 checkpoint — 2026-11-29

Notes, canonical archival slots/supported Markdown and structured journal twins now have typed replica adapters, paging and import/index recovery. Verified with 200 passing tests, one optional skip and separate-process HTTP qualifiers. Next backend milestone is scoped paired-device transport over the existing TLS boundary; the installed Android app and final design remain deferred. Identity fields, raw chat, uploads and legacy-format migration are not yet synchronized.

## Backend phase 26 checkpoint — 2026-11-29

Explicit paired-device TLS transfer is implemented and qualified over disposable loopback processes for all supported memory datasets. Regression: 231 passed, 1 optional skip. Next: secure enrollment/profile creation and reconnect controls; later integrate with native encrypted pairing profiles and qualify the actual Motorola/LAN. App design and the approved voice remain deferred/unchanged.

## Backend phase 27 checkpoint — 2026-11-30

Secure issuer/enrollment/resume CLIs now create usable paired-memory profiles without editing credentials. Qualified with 251 passing tests, 1 optional skip and real disposable TLS/process checks, including interrupted enrollment resumed with the same credential. Next: bounded reconnect/synchronization control/status. Physical Motorola/LAN and final native/app integration remain deferred.

## Backend phase 28 checkpoint — 2026-11-30

Explicit foreground reconnect control and private sync status are implemented and qualified. Selected regression: 284 passed, 1 optional skip; final targeted refinements: 74 passed. Real TLS checks cover bounded offline attempts, restart/retry, conflict status and immediate revocation failure. This closes the planned backend transport/enrollment/reconnect batch. Physical Motorola/LAN qualification and native encrypted-profile integration remain outstanding; final app design and approved voice changes remain deferred. No further phase started.

## Backend phase 29 checkpoint — 2026-11-30

Persistent one-shot reminder schedules, explicit timezone handling, revision-checked edits/cancellation, optional existing-commitment linkage and delivery claim/ack are implemented. Explicit chat commands work without LLM inference. Selected regression: 115 passed, 1 optional skip; separate-process HTTP qualification verified restart, expired-lease recovery, stale-ack rejection and no repeat after acknowledgement. The phone notification consumer, OS scheduling and native packaging remain pending; this is not yet a functioning Android alarm. App design, approved voice changes and unrelated synchronization work remain deferred.

## Backend phase 30 checkpoint — 2026-11-30

Implemented the phone-local native notification consumer using the existing companion service, account-scoped receipt deduplication and permission-aware claim/post/ack. Source/API tests and Android SDK adapter compilation passed; physical phone delivery and final APK/voice packaging remain pending. No final UI design or voice changes. All previously pending Git history was published after preserving the owner's remote README deletion with a normal merge.

## Backend phase 30 completed — 2026-11-30

The remaining Android build dependency was resolved; full Java/unit tests and Python 3.12 APK/instrumentation builds passed. Real Motorola tests verified permission-aware reminder delivery, cancellation and no repeat after app-process restart. Temporary test packages were removed and the approved voice app remained unchanged. The reminder implementation is qualified; final combined app/voice packaging and design remain deferred. No further phase started.

## Backend phase 31 — 2026-12-01

Approved reusable skills now perform a real note-writing action with explicit preview, UUID retry protection, transactional approval checks and preserved owner edits. Verified with 58 tests and real HTTP/CLI restart qualification. Next: owner-local explicit chat invocation; final app design/voice unchanged.

## Backend phase 32 — 2026-12-01

Local-owner chat can inspect/preview and explicitly run reviewed skills without model inference. Verified 68 tests and real HTTP restart qualification. Next: bounded tool-enabled agent discovery/proposal; approval remains owner-controlled.

## Backend phase 33 checkpoint — 2026-12-01

Supported declarative skills can now be discovered/proposed by tool-enabled chat and explicitly reviewed/run through owner backend controls. Selected regression: 80 passed, 1 optional live-model skip; real disposable HTTP/background-worker/restart qualification passed. Phases 31–33 establish a bounded useful skill lifecycle, not arbitrary self-improvement. Next meaningful boundary: owner review/use and selection of the next supported phone task capability. Live model proposal quality and final native review controls are pending; combined app design/voice integration remains deferred.

## Backend phases 34–35 checkpoint — 2026-12-02

Real full-companion-prompt skill qualification exposed input truncation (4,442 to 2,050 tokens) and a 240-second budget failure; full-agent proposal quality remains unverified. A compact explicit owner drafting path now succeeds with actual local model/authenticated chat for supported note/text proposals and unsupported-action rejection, while preserving strict pending-only review. Regression: 88 passed. This reaches a usable backend draft/review/run lifecycle, not autonomous code learning. Continue useful phone task capability/integration work; final native review UI/combined packaging and app design remain deferred. Keep the approved voice unchanged.

## Backend phase 36 checkpoint — 2026-12-02

Durable local call/SMS previews are implemented with 71 passing tests and real HTTP/restart qualification. The primary phone can prepare these without a laptop pairing or LLM. One-time release is only a native handoff boundary, not sent communication. Next phase 37 adds native notification review and dialer/composer opening; final app design and approved voice remain unchanged.

## Native phase 37 checkpoint — 2026-12-02

Phone-local call/SMS requests now have a compiled and physically qualified Android review/handoff adapter through the existing owner-enabled service. Verified with 79 backend/harness tests, 15 Android unit tests and two actual Motorola instrumentation cases. Outgoing intents were intercepted; no real calls/texts or external app rendering were tested. Fresh test packages removed, approved voice unchanged. Next useful task capability: explicit opt-in contact/name resolution with synthetic qualification and exact-number review, before final combined app/voice packaging and final design. No access to the owner's real contacts is authorized merely by this roadmap item.

## Backend phase 38 checkpoint — 2026-12-02

Explicit owner-selected contacts, exact alias lookup and named call/SMS previews are implemented and verified with 106 tests, real HTTP/restart qualification and Python 3.12 smoke. Android contacts and real user data were not accessed. Next phase 39 is native selected-contact import/name-aware review, using synthetic provider fixtures before any optional owner-selected real contact. Final app design, approved voice changes and combined daily-use packaging remain deferred. Full companion-agent model selection remains outside this deterministic backend qualification.

## Native phase 39 checkpoint — 2026-12-02

Explicit selected-row import and name-aware exact-number review are implemented and functionally verified on the Motorola using synthetic contacts, intercepted external intents and disposable APKs. 97 earlier/74 final selected tests, 21 Android units and two physical functional cases passed. A separate strict secure-window diagnostic failed; no screenshot protection is claimed. No real contacts or communications were accessed, test apps removed, approved voice unchanged. Next useful task integration is a deterministic owner-local path from a saved contact name to a pending reviewed phone request, with ambiguity/staleness refusal; final app design and combined voice packaging stay deferred.

## Backend phase 40 checkpoint — 2026-12-02

Saved contact names now feed deterministic pending call/SMS drafts through the authenticated owner chat route. 70 tests and real HTTP/restart checks passed; no model, real contacts or communication. Native review was qualified in phase 39; source changes still need later combined app packaging. Next reassess remaining phone/backend gaps rather than repeat local contact/voice tuning. Encrypted native memory-sync enrollment/reconnect and final daily-use voice/backend packaging remain open; final visual app design stays deferred.

## Native phase 41 checkpoint — 2026-12-02

Encrypted account-bound memory-sync adapter implemented. 100 Python tests, 23 Android units, real TLS enrollment/resume/four-dataset/revocation qualifier and three physical Motorola Keystore/restart/callback cases passed. Protocol and encrypted storage were qualified separately; full native enrollment/sync still needs phase 42 with a synthetic pinned-TLS peer and session-change/refusal checks. No final UI, recurring service, real memory transfer or approved voice change. Daily-use combined packaging stays deferred.

## Native phase 42 checkpoint — 2026-12-02

Complete native memory-sync adapter passed actual Motorola enrollment, all four datasets, encrypted process-restart reconnect and revocation/trust/account refusal. 50 focused tests and four device methods passed; no production code change. USB-assisted pinned TLS only; test tunnel/apps removed and approved voice unchanged. Next phase 43 qualifies direct private-Wi-Fi transport rather than repeat adapter unit tests. Final enrollment UI and daily-use combined packaging remain deferred.

## Native phase 43 checkpoint — 2026-12-02

Full native adapter qualified directly over private Wi-Fi with observed phone source and no USB tunnel. 52 selected tests/four device cases passed using unchanged phase 42 APKs. UFW initially blocked TCP; owner approved/added a narrow temporary rule, then reported removing it; post-removal probe is blocked again. No permanent listener, real memory or approved voice change. USB stayed attached for test control. Next phase 44 provides functional owner consent/connection controls; final visual design and combined daily-use packaging remain deferred.

## Owner priority override — 2026-12-02

This supersedes earlier next-step suggestions: deliver the standalone Motorola companion first. Wi-Fi pairing, memory synchronization, multi-device and desktop work are deferred. Unfinished phase 44 controls are preserved separately at deferred/memory-sync-controls (0707de4); active main excludes them. Next Phase 45 connects safe existing core-memory edits to the read-only phone memory view. Then prioritize useful phone-local tasks and daily reliability. Preserve the approved emotional voice; keep final visual design at the end. Do not require laptop/network setup for phone use.

## Phone-only phase 45 — 2026-12-03

Saved-memory editor qualified on Motorola: 32 backend tests, 6 qualifier tests, 26 Android units and 3 physical cases passed. Exact correction/selected clear, conflict/error preservation and restart persistence work in a disposable build. Approved installed voice app unchanged. Next phase 46 promotes the tested editor through a controlled same-package/signer update, preserving voice binaries, models and account data. No more sync/Wi-Fi or voice auditions; final visual design remains deferred.

## Phone-only phase 46 — 2026-12-03

Daily phone app received the qualified saved-memory editor through a same-identity in-place update. Verified private backup, unchanged approved native voice/model bytes, preserved data and deployed editor controls. No new speech audition. Android debug 16 KB alignment warning remains a final packaging task on this currently 4 KB-page phone. Next phase 47 connects explicit useful local tasks to the approved voice conversation path, reusing notes/reminder contracts. Final visual design, Wi-Fi and multi-device remain deferred.

## Phone-only phase 47 — 2026-12-03

Existing note/reminder commands now persist completed spoken results compatible with the approved native bridge. Source/backend and disposable embedded Motorola HTTP qualification passed; daily-app promotion pending. Next add speech-friendly explicit phrases rather than require slash commands/newlines, then promote together. No new voice auditions or final design. Notification delivery is distinct from successful scheduling.

## Phone-only phase 48 — 2026-12-03

Explicit spoken notes, timezone setup and relative reminders are now source/device-qualified and installed through a preserved-voice/data update. 76 tests and real embedded route qualification passed; owner live note dictation acceptance pending. Native microphone/voice binaries unchanged. Next Phase 49 integrates explicit daily-app background-reminder controls/delivery, using existing qualified consumer without final app redesign. Scheduling is not notification delivery. Do not resume voice auditions, Wi-Fi or multi-device work.

## Phase 48 acceptance repair — 2026-12-03

Owner live note test failed; hold Phase 49. Fix observed recognition/dispatch and misleading acknowledgement first. Verified source/device regression and selected measured Small recognition weights while preserving the approved speaking voice and native binaries. Guarded promotion and a fresh owner note test are required before claiming acceptance.

## Phase 48 acceptance verified — 2026-12-03

Real phone voice save and read accepted after Small ASR upgrade and field-punctuation repair. Actual task/store path verified; 114 tests and real Android regressions passed. Diagnostic recording deleted, approved synthesis/native binaries unchanged. Advance to Phase 49: owner-controlled reminder/companion background notifications using the existing service. Freeze voice tuning; keep final visual design, Wi-Fi/multi-device and desktop deferred.

## Phase 49 reminder qualification — 2026-12-03

Standalone reminder-only foreground service, owner permission/review/pause/cancel controls and exact wake projection are implemented. 87 Python tests, 26 Android units and the real Motorola cold-process notification/session/pause/cancellation test passed on a separate test port. Disposable apps removed; the approved app was unchanged during qualification. Daily candidate preserves all 28 native libraries and the complete model manifest, using normal port 5001. Apply it with the guarded private-backup updater, then obtain owner activation and a screen-closed notification acceptance check. Keep physical reboot/deep-idle verification explicitly pending. After that useful phone milestone, assess connecting the already implemented reviewed phone-action/skill capabilities to daily standalone use; do not resume voice auditions, sync or final design.

Phase 49 acceptance complete: guarded daily update, owner activation and screen-off notification received. Read-only backend/native receipt confirmed the exact owner-spoken test reminder delivered at its due timestamp. Proceed to useful existing phone-action/skill integration assessment, keeping physical reboot/deep-idle limitations explicit and approved voice unchanged.

## Phase 50 qualification — 2026-12-03

Bounded speech now prepares exact saved-contact call/SMS drafts and persists the spoken reply. Functional Phone requests entry reaches pending review/cancel and explicit selected-contact import. 108 Python regressions, 26 Android units and actual Motorola synthetic voice-to-review/intercepted dialer/SMS qualification passed. No real contact, communication or voice-model access in qualification. Apply the guarded daily update, then owner selects one contact explicitly and accepts preparation/review/cancel without calling or sending. Keep remaining phone-use gaps under project-brief review after that acceptance; do not resume voice auditions, peer work or final visual design.

Phase 50 acceptance complete (2026-12-04): owner saved a selected contact and accepted the correct voice-prepared call review. Exact app-level alias lookup and cancelled/unreleased backend state verified without logging raw contact data. Next Phase 51 assesses phone-only hands-free/wake readiness, first probing on-device/offline recognition availability without microphone recording, new voice models, continuous-listening activation or final design. Do not substitute cloud recognition or promise all-day wake support without phone evidence.

Phase 51 readiness assessment verified: Motorola API 37 advertises on-device recognition and English offline-language metadata. Probe used no microphone/startListening/download or daily APK change; temporary apps removed. Do not use this as evidence of wake/battery/actual recognition performance. Next Phase 52 reuses existing Vosk wake grammar/model for synthetic phone-only qualification; no real capture or owner wake activation before behavior/resources are measured. Keep approved ASR/synthesis and final-design deferral.

Phase 52 synthetic component verified: all 13 generated cases matched on Motorola (including negatives/mixed stream), 56.072s PCM decoded in 1.902s, model load 733ms and ~124.6 MiB measured PSS delta. Test-only pinned native dependencies, no microphone/daily update; test apps removed. Next Phase 53 integrates an explicit foreground-only wake/utterance/reply loop with lifecycle/account/permission stops and existing voice preserved. Background/all-day/battery and real-speaker acceptance stay separate, unverified milestones.

Phase 53 production-decoder qualification passed on Motorola: 13 wake cases, command endpoint/silence, disabled extraction and microphone-permission refusal; no owner capture. Optional foreground integration and guarded candidate preserve all 28 existing native libraries/voice manifest and add only separately pinned Vosk/JNA/public model assets. Daily update is being applied after owner availability confirmation. Next important boundary is owner-enabled foreground Hey Sora → pause → utterance → same approved reply. Keep background/all-day battery and final design separate; no new voice tuning.

Phase 53 guarded daily deployment now passed, including verified private backup and post-update data/voice/reminder preservation. Default wake is off and public wake assets were not extracted before Enable. Owner actual foreground wake/reply acceptance is the next important boundary; background/all-day microphone remains unqualified.

Phase 53 owner wake attempt failed (no perceived vibration). Matched private phone replay identified inconsistent pronunciation matching and qualified a narrow repair against the same clip plus all original synthetic confusers. Keep Phase 53 acceptance pending until the repaired daily app actually wakes/cues/replies for the owner. Do not advance to background wake based on synthetic or replay tests.

Phase 53B custom model supplied by owner is phone-compatible at shared pipeline RTF .06458; owner reports prior own-voice success and saved sensitivity is .3. Next bounded, offline separate live-check acceptance, then approved voice integration and guarded update recovery. Avoid further Vosk-only tuning or voice retraining without measured need. Original daily app remains unchanged while the earlier repair deployment is incomplete.

Phase 53B owner live wake acceptance passed with the supplied model at its saved .3 threshold. Counter six reflects extra spoken attempts confirmed by owner; no claim of exactly three or long-duration false-positive validation. Checker removed; daily app unchanged. Next Phase 53C reuses this accepted classifier in the foreground approved voice loop and resolves guarded update stability. Do not train a new voice/wake model unnecessarily.

Phase 53C integration and daily candidate qualified (26 JVM, 20 updater tests, real phone adapter/lifecycle guards, strict preservation/provenance preflight). Await owner phone availability for guarded update and then full wake/question/approved-voice acceptance. The separately accepted model and temporary checker do not substitute for conversation deployment. Background wake/battery and final design remain separate.

Phase 53C guarded deployment passed after owner availability, with a verified fresh private backup, graceful worker quiescence, unchanged old native/voice assets and matching account data. Installed 443f2556, local voice ready. Reminders were already paused and are exactly preserved; do not re-enable automatically. Owner integrated wake/question/same-voice reply acceptance remains pending.

Phase 53C owner integrated wake/reply acceptance passed. Actual custom classifier at saved .3 threshold and approved speaking/ASR bytes are preserved; full foreground conversation now works on the phone. Optional event read was unavailable after USB disconnect, not fabricated. Next core milestone: explicit owner-controlled background/screen-off voice lifecycle, independent of paused reminders and with actual device/battery qualification.

Requested capability gap — real singing: owner asked for a song and received spoken output. The current text-to-speech route has no melody/music generator. Track singing separately; preserve accepted speech voice and avoid pretending speech synthesis already performs songs. No music engine, new voice model or training was introduced in this phase.
## Active continuation — 2026-12-04, Phase 54

Phase 54 is verified: explicit 15-minute background/screen-off voice, unchanged approved voice/custom wake, strict same-identity update, owner wake/reply/notification Stop acceptance and independent stopped-service check. Do not infer all-day endurance from this bounded test. Owner-approved removal of only the failed backup recovered host capacity (about 2.4 GB free), preserving all nine verified archives. Check space before further large backups/builds and qualify longer owner-controlled sessions and interruptions. Reminders stay paused; final visual design, singing, desktop and peer expansion remain deferred.
## Active continuation — Phase 55, 2026-12-04

Explicit 15/60-minute background choices and private controlled-stop duration/count/battery evidence. Preserve accepted voice and no-auto-start semantics. 35 JVM/20 updater/3 no-microphone Motorola checks and guarded deployment passed; owner unplugged extended-mode/fresh-report check pending. A short check cannot establish one-hour completion, all-day endurance or Sora-only battery consumption. Host backup capacity must be resolved before another full archive. Final design and voice auditions stay deferred.


## Explicit sequential continuation — Phase 56 (2026-12-06)

Owner asks to proceed through phases while asleep. Retain Phase 55 as implemented awaiting real voice acceptance; this does not block independent phone-only capability work. Phase 56 connects existing supported declarative skills to native review/sample preview, explicit approval and revision-checked selection/disable. Phase 57 adds exact-input execution with persistent retry identity after review qualification. Test only disposable synthetic accounts, keep approved voice frozen, and defer final visual design, camera activation, synchronization and desktop scope.


## Phase 57 source checkpoint (2026-12-06)

Exact-input preview and persistent native run/retry implementation passed 54 JVM, 60 Python and two actual Motorola process cases, including interrupted AtomicFile recovery and edited/deleted-note protection. UI confirmation/combined promotion remain pending an unlocked phone. Next Phase 58 adds supported pending-template creation on the phone, avoiding terminal/API work for the owner; preserve explicit approval/execution and pending acceptance boundaries.


## Phase 58 source checkpoint (2026-12-06)

Phone-supported template creation and text-only execution qualified with 58 JVM, 60 Python and actual synthetic Motorola client checks. Native form/UI/combined daily promotion remain pending while keyguard is locked. Next Phase 59 exposes bounded spoken skill listing and pending checklist preparation through completed voice turns, keeping approval/execution in explicit reviewed controls. No code installation or voice-model change.


## Phase 59 source/backend checkpoint (2026-12-06)

Bounded spoken skill listing and pending checklist preparation passed 108 Python tests, 58 JVM tests and real synthetic completed-turn HTTP/history checks on Motorola. Combined native creation/review/preview/run/receipt-reopen UI qualification now compiles but remains unexecuted while keyguard is locked. Next important milestone is that combined foreground test and guarded daily promotion, followed by owner live acceptance of the existing voice repair and skill commands. Do not substitute further model tuning or unrelated UI design for that acceptance.


## 2026-12-06 — Phase 59 verified checkpoint

Baseline 392b394: 108 Python tests and 58 JVM tests passed; actual Motorola synthetic completed-voice HTTP preparation/list/refusal/deduplication/history checks passed without audio. Owner then unlocked the phone; combined foreground review/create/preview/cancel/run/receipt-reopen test exited 0. Temporary apps removed and daily app unchanged. Standard app/test compiled, and the daily candidate built offline (4m31s) and passed default strict validation with 32 unchanged native libraries and all model/wake assets preserved, no replacement exception. No owner-data/microphone/speaker use during qualification. Secret scan clean; no deletions. Evidence: docs/verification/backend_59/. Live voice acceptance stays pending. Next Phase 60 guarded daily promotion with fresh private backup.


## Phase 60 deployed checkpoint (2026-12-06)

Combined Skills controls and bounded spoken preparation are installed in daily APK 72a2a4e0 after fresh checksum-verified backup and preserved account/history/core memory. All 32 native libraries/model/wake assets remain identical. Next important boundary is owner real voice/latency acceptance (skill listing plus ordinary conversation), not further synthetic-only claims. Keep microphone off until owner action, final design/desktop/sync deferred.


## Phase 61 deployed checkpoint (2026-12-06)

Spoken reminder list/read-title/cancel-title shipped in ce992ab2 after 105 Python tests, strengthened physical embedded-route qualification and guarded fresh-backup deployment. Terminal speech punctuation is compared without rewriting titles; duplicate matches are refused and cancellation/lease protections preserved. Actual owner roundtrip pending. After that acceptance, assess the unmet explicit-request phone camera/vision capability; do not return to voice auditions or final visual design.


## Phase 62 priority override — 2026-12-06

Owner explicitly prioritizes real coding/self-improvement. Implemented a substantial executable module workflow, automated test/repair, immutable versions/diffs, previous-active rollback, local on-demand coding inference, owner API/agent tools and background typed/voice admission/progress/use. 94 selected host tests passed; Android builds passed. Phone qualification has not executed: ADB disconnected during read-only preflight before installation. No daily update occurred. Finish the prepared complete real-model/sandbox/repair/rollback/restart qualification after reconnection, then guard the combined daily promotion. Do not return to tiny reminder/translation/voice-tuning slices or mark self-improvement complete from these host tests. Broader automatic missing-capability routing, core-source patches and imported skills remain subsequent coding milestones; camera and final design stay deferred behind this priority.

## Phase 63 — explicit self-improvement (2026-12-07)

Host-verified bridge from deliberate owner requests to the Phase 62 coding engine. Bounded learned modules can be generated, tested, repaired, versioned, activated, and rolled back. Core/device/native/GitHub-install requests stop at staged review. Next: trusted GitHub skill acquisition and signed core-change workflow.

## Phase 64 — trusted GitHub manifest import (2026-12-07)

Added a read-only, owner-authenticated importer for bounded declarative JSON manifests from raw GitHub. Imported content becomes a pending proposal only; no cloning, execution, package installation, approval, or native/core mutation occurs. Next: signed/trusted-source policy and explicit review flow.

## Phase 65 — digest-pinned sources (2026-12-07)

GitHub manifest imports now require an explicit SHA-256 pin and verify bytes before saving a pending proposal. Next: optional signed manifests and a phone review surface.

## Phase 66 — trusted Ed25519 signatures (2026-12-07)

Optional Ed25519 verification is layered onto digest-pinned imports using a preconfigured device trust allowlist. Next: phone review and explicit approval UX.

## Phase 67 — phone-reviewable provenance (2026-12-07)

Persist repository/ref/path, digest, URL, and signature status with imported proposals so the phone can show exactly what will be reviewed. Next: explicit phone approval UX.

## Phase 68 — phone review bundle (2026-12-07)

Added a read-only owner-authenticated review contract exposing proposal provenance, control state, and safe next actions. Next: implement the phone review UI and explicit approval controls.

## Phase 69 — guarded daily promotion blocked (2026-12-07)

Candidate build and identity checks passed, but promotion stopped before backup/install because approved foreground-wake runtime/AAR inputs were unavailable. Restore verified inputs before retrying; do not weaken preservation checks.

## Phase 70 — phone-local Qwen provider (2026-12-07)

Added an Android file-picker import for `qwen.gguf` and a loopback-only provider bridge that binds the running phone-local model to normal Chat and Memory tiers. Host verification and APK compilation passed; phone installation/import/live Chat verification are the next bounded acceptance step.
