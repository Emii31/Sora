# Phase 43 — Direct private-Wi-Fi native memory sync

2026-12-02. Starting checkpoint: 93537e1 (phase 42). Status: in progress.

Both devices report a private Wi-Fi address on the same subnet. Reuse the already qualified APKs without changing production source. Extend only the disposable test harness with a TLS listener bound to the specific private laptop address and a generated matching certificate. No wildcard/public listener, USB tunnel, persistent firewall/service change or real memory. USB remains connected for instrumentation control, so this phase proves a Wi-Fi data path rather than a physically unplugged test. Verify the peer sees the phone's expected Wi-Fi source address, then remove temporary apps/listener and preserve approved voice.

## Network boundary reached

52 selected tests passed. First attempt lost USB before enrollment and was cleaned after reconnection using marker/hash proof. Second attempt timed out connecting to the private peer before TLS; no direct-Wi-Fi pass. Both devices route via wlan0; a credential-free private TCP listener works locally but the phone cannot reach it. UFW is enabled with default input DROP. Owner approved a narrow temporary phone-to-laptop wlan0/TCP 19443 rule. sudo cannot elevate in this execution environment (no_new_privileges), so the owner must run the provided command in their own terminal, then remove the exact rule after qualification. No agent firewall change or bypass occurred. Source helper now supports a validated fixed LAN test port. Current status: awaiting this manual network step, not verified.

## Final verification

After the owner added the approved phone-specific rule, all four actual native instrumentation cases passed directly over private Wi-Fi. The TLS peer observed the expected phone Wi-Fi source for replica transfers; no ADB reverse mapping was created. Enrollment, all four datasets with archive/journal read-back, encrypted restart/reconnect, account/token/UI-thread/subset refusal, remote revocation, removed trust and local-only forget passed. Same APKs as phase 42; production unchanged. 52 selected tests passed. Test packages and TLS listener removed, prior ADB mappings preserved, approved voice APK unchanged and private data untouched.

Owner then reported removing the exact temporary UFW rule. A follow-up credential-free probe again worked locally and was blocked from the phone, consistent with removal. Privileged rule-list diff was unavailable; cleanup evidence distinguishes owner confirmation and TCP observation from a privileged audit. No root bypass or permanent firewall change. Phase status: verified direct-Wi-Fi data path; USB remained attached for test control, so physically unplugged operation is not claimed. Next phase 44 adds functional owner consent/connection controls while final app design remains deferred.
