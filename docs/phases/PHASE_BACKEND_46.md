# Phase 46 — Preserve approved voice while updating the daily phone app

2026-12-03. Status: verified. Starting checkpoint: 46cf0eaa5fc4820255dd180f7cb26bdde20870f9.

Promote the Phase 45 tested saved-memory editor into the existing standalone phone app. Keep the same package/signing identity, all approved native voice libraries and the voice model manifest. Never uninstall or clear account/model data. No Wi-Fi, sync, microphone audition or final visual design.

## Candidate and preflight

Built the phoneprobe variant offline with the approved APK's additional native libraries, using an external Gradle initialization script rather than changing the permanent application ID. Build exit 0 in 1m 37s. Candidate SHA256: 4c71a1b6ee7208ac422a0fd2da4a5e96ce06a18a451ae0bda93bba3f8c02feff. Previous APK SHA256: 1103ef6478a0c871e5395eede7dfd5c16de68c092a3c5257cf20787aebe4b331.

Verified same package and signer, all 28 native libraries byte-identical and the exact same debug voice model manifest. Eight preflight tests passed, including refusal before installation when backup verification fails. Verified the device checksum command using only the public word Sora.

## Private-data protection

The project drive does not enforce owner-only permissions, so it is unsuitable for personal-data backups. Use the permission-enforcing home visualization directory's sora-private-backups folder with mode 0700 and backup files 0600. The updater reads the current local-account credential only in memory, sends it to fixed phone-loopback read routes through stdin, and never logs response content. Snapshot hashes remain only in the private backup. Copy and checksum the stopped app's files, shared preferences, no-backup state and other present persistent roots before installation. Compare private data again immediately after installation and compare account history/core memory after startup. Do not silently restore or erase data on a mismatch.

The controlled updater is running; no completed promotion or voice-quality verification is claimed yet. Detailed APKs/build logs remain outside Git in recovery/backend_46. Only sanitized result booleans and public code hashes may become repository evidence.

## Final result

In-place update completed successfully. The verified full private backup is retained in the protected home folder; personal files, credentials and snapshot hashes are excluded from Git. Exact stopped-app tar checksum matched immediately after installation. History and both core blocks matched after startup. Local voice bridge is ready after normal warmup. No uninstall, data clear, Wi-Fi/peer connection, microphone recording or speech-quality audition. Installed APK hash matches the reviewed candidate.

Read-only physical UI check opened Memory and verified enabled Edit about you and Edit our relationship controls, then closed without saving or clearing. Initial fixed-label automation needed case-insensitive matching because Android renders buttons in uppercase; no application fix or personal edit was required.

Android displayed a debug compatibility notice for the preserved native libraries' 16 KB alignment. Dismissed with OK only, without changing the persistent warning setting. Current Motorola reports 4096-byte pages and the runtime is working. Record alignment as final-release packaging work; do not claim universal 16 KB support or alter approved voice binaries during this phase.

Evidence: docs/verification/backend_46/{promotion_result.json,deployed_ui.json,candidate_validation.json,preflight_tests.txt,EVIDENCE.md}. Eight preflight tests passed. Phase 45's three synthetic physical cases qualify edit/save/conflict behavior; this phase checks real installation/data preservation and read-only controls, not mutation of owner memory. Next phase 47 is useful phone-local task integration through existing contracts, without final design or sync work.
