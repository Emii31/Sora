# Proposed backup cleanup — not applied

Keep the three newest complete verified snapshots. Remove only the seven older archives listed below if the owner approves. Current phone data, source, APKs, and the retained three snapshots stay intact. Failed-attempt metadata and every backup receipt remain; this proposal deletes archive payloads only and does not authorize automatic future deletion.

| Action | Backup directory | Dhaka file time | Archive GB |
|---|---|---|---:|
| KEEP | `phone-update-61d265d5de844a06a457d819eb2ebe4c` | 2026-12-04T23:59:53+06:00 | 1.94 |
| KEEP | `phone-update-a1d868b771eb487c9b73e428b84dfef2` | 2026-12-04T23:06:04+06:00 | 1.94 |
| KEEP | `phone-update-b83f16dc31e24b97b340e115cfa5040a` | 2026-12-04T14:08:10+06:00 | 1.93 |
| REMOVE ONLY IF APPROVED | `phone-update-92ee09cb106b44b8918e0a22d4eefc53` | 2026-12-04T02:01:31+06:00 | 1.86 |
| REMOVE ONLY IF APPROVED | `phone-update-66593966478142bc874a6fd41c729edd` | 2026-12-04T00:17:17+06:00 | 1.86 |
| REMOVE ONLY IF APPROVED | `phone-update-d77f8cd8af8547be8d1ff547da7b1fd4` | 2026-12-03T12:35:55+06:00 | 1.86 |
| REMOVE ONLY IF APPROVED | `phone-update-8bff24af0e534b5b8ae1d076cdef3b80` | 2026-12-03T11:13:32+06:00 | 1.86 |
| REMOVE ONLY IF APPROVED | `phone-update-d90aba9079d6448fbc076f9274a8a135` | 2026-12-03T01:45:15+06:00 | 1.74 |
| REMOVE ONLY IF APPROVED | `phone-update-3e1b18c8f3854f57b9e0850681573c31` | 2026-12-03T01:13:34+06:00 | 1.74 |
| REMOVE ONLY IF APPROVED | `phone-update-98a2f40e4e214b2aa693ce3514162d4a` | 2026-12-03T00:44:49+06:00 | 1.74 |

Estimated recovery: 12.67 GB. Before any deletion, recheck the exact plan and fully rehash all three retained archives against their receipts. Preserve every archive if a guard fails.


## 2026-12-05 — Explicit one-time backup retention cleanup

Owner approved keeping the newest three verified snapshots and deleting only the seven older archive payloads listed in BACKUP_RETENTION_PLAN.md. All ten planned archives were rehashed before action. Removed exactly 12,672,667,648 bytes; the retained three archive payloads and all ten backup receipts/metadata remain. Two unrelated incomplete-attempt archives were outside this approval and remain untouched. No phone data changed and no automatic future cleanup was authorized. Receipt: docs/verification/backend_55_repair/backup_cleanup_receipt.json. Independent inventory confirms the exact seven absent and exact three present; disk space is sufficient to prepare the next guarded backup.
