# Phase 66 — Trusted Ed25519 manifest signatures

Status: implemented and host-verified; no phone deployment.

GitHub skill imports optionally accept an Ed25519 signature and public key in addition to the required SHA-256 pin. Signed imports are accepted only when the key is already in `SORA_TRUSTED_GITHUB_ED25519_KEYS` and the signature verifies over the exact downloaded bytes. Unsigned imports retain digest-only compatibility; malformed, untrusted, or invalid signatures are rejected.

No proposal is approved or executed by this phase. No cloning, package installation, APK/native mutation, or automatic trust-key enrollment was added.

Verification: 40 focused tests passed, including valid signature and untrusted-key rejection.
