# Phase 53 repair — Real wake pronunciation and visible cue

2026-12-04. Status: in progress. Baseline: b4b79b1305f590948c4526b2d1264170d7f188da. Owner reported repeatedly saying Hey Sora without vibration. Status remained the ready wake prompt, microphone permission and touch haptics were enabled, and wake model was installed. This is a failed owner acceptance, not a completed live wake milestone.

Owner explicitly consented to retaining one short manually triggered sample privately for local comparison and deletion. Existing Hold-to-talk captured 7.5 seconds; no assistant microphone activation or upload. Baseline replay through the exact Motorola production Engine accepted one of two wake repetitions and rejected the other after added silence. Laptop baseline agrees. This proves inconsistent acceptance for that sample, not that every reported absent vibration has the same cause. No transcript/audio in committed evidence.

Repair adds only the specific phonetic variant identified locally, preserves explicit confuser rejection, uses a stronger system-respecting LONG_PRESS cue on the enabled control with visible Heard Hey Sora status, and records only fixed lifecycle/cue event names (no recognized text/audio). Ready wake status is now posted only after AudioRecord actually enters RECORDSTATE_RECORDING. Approved ASR/synthesis/model/endpointing remains unchanged. Host replay now accepts both repetitions; phone repaired replay and 13 synthetic negatives/positive cases are pending. Private audio/comparison transcripts must be deleted immediately after comparisons, before deployment; verify cleanup without storing paths/content.

Source backups: /mnt/data/Companion/recovery/backend_53_repair/before/. Private recording stays only in owner-only backup storage until deletion. Do not weaken updater checks; preserve all 30 current native libraries and wake/voice manifests for any daily repair. No background listening, final design or more voice auditions.

## Matched repair qualification — passed

On the exact Motorola production Engine, the same consented 7.5-second clip improved from one accepted repetition to two after a trailing silence tail; independent unchanged baseline decoder still accepts one/rejects one in the comparison. Raw sample without a trailing endpoint has only one completed wake, so added silence is explicitly reported, never hidden. All 13 generated positives/confusers/mixed-stream cases still passed with unchanged expected results. Real command endpoint/silence and microphone-permission refusal also passed; 26 JVM tests and 12 updater preflights passed. No new model/native/synthesis changes. All guarded disposable apps removed, daily APK unchanged by qualification.

Host diagnostic recording and private comparison transcripts deleted; capture-watch remote copy and replay phone copies removed. A different daily transient capture checksum was detected and deliberately left untouched, rather than deleting unrelated/new owner data. No audio upload or raw transcript committed. See private_cleanup.json. Daily repair build/preservation preflight and guarded deployment are next; owner live wake/cue/reply still unverified.

## Daily repair preservation preflight — passed

Frozen candidate SHA-256 `f0e44062a534b5d1e8150e8ebec9be2229b467b9e10dea9fe95da459051d5b24`. Normal updater validation passed with no exception flags: all 30 native libraries, complete approved voice manifest, wake manifest and every public wake asset are byte-identical to the installed Phase 53 APK. Identity/signature/version checks passed. Sora remained foreground, and guarded fresh-backup promotion has started. Live wake/cue/reply still awaits owner acceptance; no microphone enabled by assistant.

Diagnostic limitation: the installed laptop Vosk wrapper lacks SetEndpointerMode, so an initial optional host short-endpoint comparison raised AttributeError. No short-endpoint result is claimed and no endpoint policy was changed; baseline/repair decisions use the actual Motorola Engine replay plus ordinary host grammar comparison.

## 2026-12-04 — Repair deployment incomplete; supplied classifier assessed

Guarded updater tool session ended without a completion receipt. Latest archive is unverified; independent phone check confirms the unchanged initial Phase 53 APK (9ff79290...) remains installed and the daily app is running. Repair candidate was not installed; exit cause was not observed. Do not bypass guards, infer success or repeat blind full backups. Owner then supplied an explicit hey_sora.onnx file. Schema inspection and pinned synthetic-only local smoke test passed; positive wake samples score .846/.888, near-phrase Hey sore .779 at provisional .5 threshold. These are classifier smoke results, not owner/phone acceptance. No user training recordings were accessed. Separate Android-test-only native pipeline parity assessment is in progress, preserving the daily app.
