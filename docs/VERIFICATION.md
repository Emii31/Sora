# Verification

- **Workspace structure**: Created (verified).
- **CLAUDE.md rules**: Implemented and verified (updated with editing guardrails).
- **Python Environment**: Established using Python 3.11.18.
- **Legacy Tests**: `tests/test_identity_aliases_cascade.py` -> 34/34 passed (`0`).
- **Phase 2A Verification**:
  - `templates/login.html`: Translated and rebranded to Sora, including login copy correction.
  - `/api/health`, `/app`, `/login`: `200 OK` verified.
- **Phase 2B Rollback**:
  - Phase 2B main template translation was rejected due to destructive large-scale file truncation (`templates/index.html` reduced from 12,807 lines to 2,421 lines).
  - `templates/index.html` fully restored to HEAD (`cbea20b436a255e3cd26d952aaf952c003990b65`), verified via `git hash-object` and byte identity.
- **Phase 2B.2 Verification**:
  - `templates/index.html`: Identity settings panel fields, button labels, and save feedback messages translated.
  - Preservation checks: Script blocks and Style blocks verified identical (with authorized exceptions for UI strings).
  - `git diff --check`: PASS.
  - Backup: `/mnt/data/Companion/recovery/20261107_emergency_recovery/index_before_phase_2B_2_patch.html`.
- **Phase 2B.3 Verification**:
  - `templates/index.html`: AI Models settings panel fields, button labels, descriptions, and save/test feedback messages translated.
  - Preservation checks: Script blocks and Style blocks verified identical (with authorized exceptions for UI strings).
  - `git diff --check`: PASS.
  - Test suite coverage recovery: All 9 original test functions in `tests/test_owner_ai_config_frontend.py` fully restored and verified (18/18 tests passed across frontend, backend, and self-profile suites). Evidence saved under `docs/verification/phase_02B_3/test_results.txt`.
  - Backup: `/mnt/data/Companion/recovery/20261107_emergency_recovery/index_before_phase_2B_3_patch.html`.
- **Phase 2B.4 Verification**:
  - `templates/index.html`: Devices settings panel headings, status labels, disconnect button, loading/empty/error messages, online/offline labels, last-active prefix, device-removal tooltips, confirmations, and fallback errors translated to English.
  - Preservation checks: Script blocks, Style blocks, DOM IDs, handlers, URLs, payload keys, escaping preserved.
  - `git diff --check`: PASS.
  - Line count: 12806 (preservation target was 12807; -1 line due to space-saving layout difference — previously a white-space formatting detail, now single empty line per hunk).
  - Test suite check: Frontend, backend, and self-profile tests all pass; evidence under `docs/verification/phase_02B_4/test_results.txt`.
  - Backup: `/mnt/data/Companion/recovery/20261108_device_backup/index_before_phase_2B_4_patch.html`.
- **Session History Prefix Verification**: All prior history sections preserved verbatim; appended new entries only (programmatic prefix check passed).
- **Recovery Backup**:
  - Saved under `/mnt/data/Companion/recovery/20261108_device_backup/` with full manifest and file hashes.

- **Phase 2B.5 Verification (REPAIRED)**:
  - **Correction**: Prior verification history was accidentally replaced. Phase 2B.5 is partially implemented, not complete. The 18 tests are a selected regression subset. Browser verification remains pending.
  - `templates/index.html`: System account and desktop-preference settings panel translated to English.
  - Preservation checks: Script blocks, Style blocks, DOM IDs, handlers, URLs, payload keys, escaping preserved.
  - `git diff --check`: PASS.
  - Line count: 12807 (restored).
  - Test suite check: Frontend, backend, and self-profile tests all pass (regression verified, with repaired specific assertions).
  - Backup: `/mnt/data/Companion/recovery/20261108_system_backup/index_before_phase_2B_5_patch.html`.

- **Phase 2B.5 Completion Verification (FINAL)**:
  - `templates/index.html`: Final translation of dynamic System panel strings (hotkey recording feedback, reset button, save-button feedback, and Miru-to-Sora branding in account descriptions).
  - Preservation checks: Script blocks, Style blocks, DOM IDs, handlers, URLs, payload keys, escaping preserved.
  - `git diff --check`: PASS.
  - Test suite check: 9/9 frontend tests passed; syntax validated.
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py` (pre-commit check verified).
  - Browser verification: Pending.


- **Phase 2B.6 Verification (Screen Observation & Wallpaper Settings)**:
  - templates/index.html: Screen observation and Android Live2D wallpaper UI strings translated to English with Sora branding.
  - Handlers and helpers translated: _toggleAndroidScreenCapture, _updateAndroidCaptureUI, _updateAndroidWallpaperUI, _syncAllScreenCaptureUI, _updateCaptureHeaderIcon.
  - Preservation checks: Script blocks, Style blocks, DOM IDs, handlers, URLs, payload keys, escaping preserved. Line count 12807 preserved exact.
  - git diff --check: PASS.
  - Test suite check: 48/48 tests passed across owner AI frontend, Linux settings, user settings, and mobile notification memory UI suites.
  - History Prefix Integrity: Enforced by scripts/check_history_append_only.py 7499308930f8434154450e4921c4205160dac680.
  - Browser verification: Pending.
  - Backup: /mnt/data/Companion/recovery/phase_02B_6_backup/index.html.


- **Phase 2B.7 Verification (Characters List & Detail-Display Translation)**:
  - templates/index.html: Characters list, card display labels, and detail panel headings/fields/actions translated to English with Sora conventions.
  - Components translated: Character list header, upload button, loading/empty/error states, card In Use badge, detail panel navigation, preview actions, Live2D layout controls, detail form fields, style prompt hints, advanced settings, and action buttons.
  - Deferred items: Action dialogs (`deleteModelConfirmModal`), action handlers and save flash messages.
  - Preservation checks: Script blocks, Style blocks, DOM IDs, handlers, URLs, payload keys, escaping preserved. Line count 12807 preserved exact (32 additions, 32 deletions).
  - git diff --check: PASS.
  - Test suite check: 68/68 tests passed across owner AI frontend, Linux settings, user settings, mobile notification memory UI, and persona suites. Inline JS syntax validated via node.
  - History Prefix Integrity: Enforced by scripts/check_history_append_only.py 6154ca66c726c6d42c84d305ec4088921afbf8c7.
  - Browser verification: Pending.
  - Backup: /mnt/data/Companion/recovery/phase_02B_7_backup/index.html.

- **Phase 2B.8 Verification (Character Action Dialogs and Feedback Translation)**:
  - templates/index.html: Character action dialogs, saving/loading feedback, and action messages within Characters settings panel translated to English.
  - Components translated: Deletion confirmation modal, save/load/success/fallback feedback, layout save feedback, avatar upload messages, model upload progress/validation, rename dialog, character activation feedback, and soul-editor controls/feedback.
  - Preservation checks: Script blocks, Style blocks, DOM IDs, handlers, URLs, payload keys, escaping preserved. Line count 12807 preserved exact (44 additions, 44 deletions).
  - git diff --check: PASS.
  - Test suite check: 68/68 tests passed across owner AI frontend, Linux settings, user settings, mobile notification memory UI, and persona suites. Inline JS syntax validated via node.
  - History Prefix Integrity: Enforced by scripts/check_history_append_only.py 7b3e2809912926ed37c0ed1763fefb23dd288e57.
  - Browser verification: Pending.
  - Backup: /mnt/data/Companion/recovery/phase_02B_8_backup/index.html.

- **Phase 2B.9 Verification (Chat Controls and Frontend Feedback Translation)**:
  - templates/index.html: Chat composer, companion-panel, and feedback UI translated to English.
  - Components translated: Chat placeholder, Send button, Voice Input tooltip, Companion panel header/description/controls, New Messages indicator.
  - Preservation checks: Script blocks, Style blocks, DOM IDs, handlers, URLs, payload keys, escaping preserved. Line count 12807 preserved.
  - git diff --check: PASS.
  - Test suite check: 68/68 tests passed across regression suite. Inline JS syntax validated via node.
  - History Prefix Integrity: Enforced by scripts/check_history_append_only.py 822ee379f993b8c5dda77eb97a83b84a577c1ae5.
  - Browser verification: Pending.
  - Backup: /mnt/data/Companion/recovery/phase_02B_9_backup/index.html.

- **Phase 2B.9 Deployment Fix & Test Specificity Verification**:
  - `templates/login.html`: Restored `miru/server:0.2.0` image identifier in `selfImage` input default and JS fallback.
  - `tests/test_first_run_wizard.py`: Added explicit image default assertions (`miru/server:0.2.0`), restored scoped `<h1>API Key</h1>` assertion, port selection checks, and previous deployment task checks.
  - Test suite check: 7/7 passed (`tests/test_first_run_wizard.py` and `tests/test_chat_error_copy.py`). Evidence under `docs/verification/phase_02B_9_deploy_fix/test_results.txt`.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py e40d2dbe88f00d794397d2186c7353995148789b` (PASSED).

- **Phase 2B.10 Verification (Onboarding Questionnaire Translation)**:
  - `templates/login.html`: Aligned `selfHostHome` default to `/opt/miru-host`.
  - `templates/index.html`: Translated onboarding overlay UI strings, buttons, questions, placeholders, and option values while preserving question keys and submission payload structures.
  - Test suite check: 20/20 passed (`tests/test_first_run_wizard.py`, `tests/test_chat_error_copy.py`, `tests/test_onboarding_persistence.py`, `tests/test_onboarding_api_setup_skip.py`, `tests/test_onboarding_async.py`). Evidence under `docs/verification/phase_02B_10/test_results.txt`.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 778bf240ff626a40b66cf3137bff56ac10464233` (PASSED).

- **Phase 2B.11 Verification (Memory Browser Overview Translation)**:
  - `templates/index.html`: Translated Memory browser overview UI strings (domain tab labels Projects/People/Topics/Self, loading/error states, empty state message with dynamic character name and neutral pronouns, archived section heading, card last-active metadata, status badge tooltips, and quick-entry cards Core Portrait / Journal / DDLs & Commitments).
  - Preservation checks: Domain keys (`project`, `person`, `topic`, `self`), item counts, icons, archive visibility rules, caching, routes, stored memory data, and 12,807-line template preserved exact.
  - Test suite check: 13/13 passed (`tests/test_memory_browser_dom_render.py`, `tests/test_mobile_notification_memory_ui.py`). Evidence under `docs/verification/phase_02B_11/test_results.txt`.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 5067d9db4f3d5beb7b8d7785968c133e9461d5f9` (PASSED).

- **Phase 2B.12 Verification (Memory Detail View and Action Dialogs Translation)**:
  - `templates/index.html`: Translated Memory detail view and action handlers/dialogs (loading/error states, status labels, metadata fields, delete button, archive confirmation, delete confirmation, edit modal, and merge dialog).
  - Preservation checks: Internal slot keys, request methods, routes, payload structures, cache invalidation (`_invalidateMemoryCache`), navigation, stored memory content, and 12,807-line template preserved exact.
  - Test suite check: 13/13 passed (`tests/test_memory_browser_dom_render.py`, `tests/test_mobile_notification_memory_ui.py`). Evidence under `docs/verification/phase_02B_12/test_results.txt`.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 5343bb58e959662fb8944c91a9928513b4535783` (PASSED).

- **Phase 2B.13 Verification (Core Portrait and Journal Views Translation)**:
  - `templates/index.html`: Translated Core Portrait view (`navCoreMemory`, `_renderCoreMemoryHtml`, `_renderCoreMemoryBlock`) and Journal views (`buildJournalListHtml`, `buildJournalBookHtml`, `showMiruJournalList`, `viewJournalDetail`, `_buildJournalGalleryHtml_LEGACY`, `_shareJournalAsPng`).
  - Components translated: Loading/error states, Core Portrait header/status/blocks, Journal list header/subtitle/today pending/legacy hints, Journal book reader (highlights, narrative fallback, stats strip, legacy badge, prev/next buttons, share button/toasts).
  - Preservation checks: Stored entries, narratives, Markdown, dates, counts, character names, routes, cache behavior, back targets, escaping, and 12,807-line template preserved exact.
  - Test suite check: All tests passed (`tests/test_memory_browser_dom_render.py`, `tests/test_journal_navigation_frontend.py`, `tests/test_mobile_notification_memory_ui.py`). Evidence under `docs/verification/phase_02B_13/test_results.txt`.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py a0e31fd458c00e765524281e872e04c8f83043ae` (PASSED).

- **Phase 2B.14 Verification (Commitments Overview and Journal Localization)**:
  - `templates/index.html`: Finalized Journal date formatting (`_journalFormatDate` returning English month and weekday) and escaped character name in Journal header. Translated Commitments tracker (`navDDLTracker`, `_loadDDLView`, `_buildDDLViewHTML`, `_buildDDLListView`, `_ddlItemCard`) including headers, view toggle buttons, stats badges, add form, and list items.
  - Preservation checks: Internal identifiers, status values, routes, payloads, caching, date logic, saved user content, and 12,807-line template preserved exact.
  - Test suite check: 19/19 passed (`tests/test_journal_navigation_frontend.py`, `tests/test_commitment_dedup.py`, `tests/test_commitment_id_stability.py`, `tests/test_mobile_notification_memory_ui.py`). Evidence under `docs/verification/phase_02B_14/EVIDENCE.md`.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py c6fa892af815d5fcda928d6af776eb791e192732` (PASSED).

- **Phase 2B.14 Verification (Commitments Overview Final Correction & DOM Verification)**:
  - `templates/index.html`: Complete translation of Commitments tracker UI strings in `_buildDDLViewHTML`, `_buildDDLListView`, `_ddlItemCard`, and `_buildDDLCalendarView`.
  - Node DDL DOM execution check: Executed `_buildDDLViewHTML` in Node with synthetic items; confirmed presence of "Commitments", "List", "Calendar", "Commitment Title", counts, and English labels, and absence of Chinese labels.
  - Test suite check: 20/20 passed (`tests/test_memory_browser_dom_render.py`, `tests/test_journal_navigation_frontend.py`, `tests/test_commitment_dedup.py`, `tests/test_commitment_id_stability.py`, `tests/test_mobile_notification_memory_ui.py`). Evidence under `docs/verification/phase_02B_14/test_results.txt`.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace, 12807 lines exact).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 0e1cd05d7665984df558cd99aab49ec28dd941c6` (PASSED).

- **Phase 2B.15 Verification (Commitments Calendar Localization & Samsung String Restoration)**:
  - `templates/index.html`: Translated day-detail heading in `_ddlShowDayDetail` (`Commitments for [dateStr]`) and restored Samsung background keep-alive instruction string. Preserved 12,807 lines exact, Monday-first layout, date keys, and handlers.
  - Node & DOM verification: Fixed synthetic month and commitments tested in Node; confirmed English heading, Monday-first layout, and correct date handler integration.
  - Test suite check: 20/20 passed (`tests/test_memory_browser_dom_render.py`, `tests/test_journal_navigation_frontend.py`, `tests/test_commitment_dedup.py`, `tests/test_commitment_id_stability.py`, `tests/test_mobile_notification_memory_ui.py`). Evidence under `docs/verification/phase_02B_15/test_results.txt`.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace, 12807 lines exact).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 696056bb7ddaf1eacd4182c2b31929f51372dff1` (PASSED).

- **Phase 2B.16 Verification (Emotion Calendar Overview Localization)**:
  - `templates/index.html`: Translated Emotion Calendar overview UI strings (`navEmotionCurve`, `_buildEmotionCalendarHtml`, and loading state in `_emotionDayDetail`) to English with Sora conventions. Covers title ("Emotion Calendar"), subtitle, month/year displays (`Nov 2026`), navigation labels, day tooltips (`[count] entries`), monthly overview ("Monthly Overview", recorded days, chip counts, monthly avg valence), and "Today" quick link ("View Today's Details →").
  - Preservation checks: Monday-first layout, local date calculations (`_miruLocalDateKey`), month keys, day-click dates (`_emotionDayDetail`), mood codes, colors, cache keys, routes, and saved content preserved. Exact 12,807 lines maintained.
  - Node & DOM verification (`tests/test_emotion_calendar_dom.js`): Verified English month displays, Monday-first weekday order (`Mon`-`Sun`), day handler integration, and tooltip counts.
  - Test suite check: 26/26 passed (`tests/test_emotion_local_date_frontend.py`, `tests/test_miru_emotion_v2.py`, `tests/test_miru_emotion_api.py`, `tests/test_mobile_notification_memory_ui.py`). Evidence under `docs/verification/phase_02B_16/test_results.txt`.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace, 12807 lines exact).

- **Phase 2B.17 Verification (Emotion River Day View Translation)**:
  - `templates/index.html`: Translated Emotion River day view UI strings (`buildEmotionCurveHtml`, `drawMoodRiver`, `_EMO_SOURCE_GLYPHS`) to English with Sora conventions. Covers title & subtitle, dynamic date headers (`Emotion River · Today` / `Emotion River · YYYY-MM-DD`), empty states, summary stats (`Avg Valence`, `Avg Intensity`, `Peak`, `Trough`, `Records` with singular/plural support), sources section, timeline log (`Emotion Log`, `1 record`, `N records`, `N records · Compressed M raw entries`, `Nx repeats`), canvas axis poles (`High`, `Low`), and hover tooltips.
  - Preservation checks: Chart logic, smoothing, mood codes, colors, local date calculations (`_miruLocalDateKey`), and saved data preserved. Exact 12,807 lines maintained.
  - Node harness verification (`tests/test_emotion_river_dom.js`): executed real `buildEmotionCurveHtml` parser with DOM/canvas mocks; verified empty/populated views for today and past dates, hover tooltips, and singular record count ("1 record").
  - Test suite check: 26/26 passed (`tests/test_emotion_local_date_frontend.py`, `tests/test_miru_emotion_v2.py`, `tests/test_miru_emotion_api.py`, `tests/test_mobile_notification_memory_ui.py`). Evidence under `docs/verification/phase_02B_17/test_results.txt`.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace, 12807 lines exact).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py fef04e781668d6e1607fdd54fa504aa9594d0081` (PASSED).

- **Phase 2B.18 Verification (My Mood Dashboard Translation)**:
  - `templates/index.html`: Translated My Mood dashboard UI strings (`navMiruEmotion`, `buildMiruEmotionHtml`, `buildMiruEmotionRiver`) to English with Sora conventions. Covers headers (`Mood Dashboard`, `Mood River`, `Mood Log`), subtitles, hero relationship card (`Together for N days`, `📅 First met YYYY-MM-DD`), current mood display, stats, and timeline log with singular/plural support and empty state (`No mood records yet`).
  - Preservation checks: Mood descriptions, character names, mood codes, relationship dates, numeric values, color interpolation (`_miruValenceColor`), and chart behavior preserved. Exact 12,807 lines maintained.
  - Node DOM harness (`tests/test_miru_emotion_dom.js`): executed real renderer with synthetic empty/populated histories, day counts, stored mood text, numeric values, and hover tooltips.
  - Test suite check: 37/37 passed across emotion-related and core UI suites. Evidence under `docs/verification/phase_02B_18/test_results.txt`.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace, 12807 lines exact).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 785be5045948c9c8153fc8e06416cdf77aaa62df` (PASSED).

- **Phase 2B.19 Verification (Screen Observation Permission Guides Localization)**:
  - `templates/index.html`: Translated screen observation permission guides and modals (`_showCaptureGuide`, `_showDesktopScreenshotGuide`, `_showClientScreenRecordingModal`, `_permModalEnableWindows`) to English with Sora conventions. Covers first-time guidance toast, fallback toast, client-mode observation modal across macOS, Windows, and Linux states, privacy and lifecycle notes, button labels (`Test and Enable Screen Observation`, `Retest Screen Capture`, `Open System Settings → Screen Recording`, `I Have Authorized, Retry Now`, `Not Now`, `I Have Set This Up`), native bridge test feedback, and error states.
  - Preservation checks: Permission checks, capture defaults, native bridge calls, settings destinations, retry behavior, per-device state, and exact 12,807 line count (`templates/index.html`) preserved.
  - Node DOM harness (`tests/test_capture_guide_dom.js`): Exercised macOS, Windows, and Linux modal rendering and confirmation states.
  - Test suite check: 55/55 passed across capture recovery frontend, Linux settings, user settings, Windows platform, and Linux launcher test suites. Evidence under `docs/verification/phase_02B_19/test_results.txt`.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace, 12,807 lines exact).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 9f5e9c974627919d8ee626a453a7afdcb35e732f` (PASSED).

- **Phase 2B.20 Verification (Android Background Keep-Alive Guide Localization)**:
  - `templates/index.html`: Translated the Android background keep-alive guide (`_showBgKeepAliveGuide`) in `templates/index.html` to English with Sora conventions. Covers heading (`"Background activity settings"`), explanation (`"To ensure Miru can continuously observe the screen, please complete the following settings:"`), acknowledgment button (`"Got it"`), and manufacturer-specific steps (vivo, OPPO/OnePlus/Realme, Xiaomi, Huawei/Honor, Samsung, generic fallback) translated to English with menu paths preserved, using `"Miru"` as the app identifier in Android settings. Added contextual note that menu names can vary by device.
  - Preservation checks: Manufacturer detection logic, one-time display flag (`miru_bg_guide_shown`), dismiss behavior, exact 12,807 line count (`templates/index.html`) preserved, APK update text and native Android strings for later.
  - Node DOM harness (`tests/test_bg_keep_alive_guide_dom.js`): Verified all 6 manufacturer branches (Samsung SM-G991B, Xiaomi 13, vivo X90, OnePlus 11, HONOR Magic5, Google Pixel 8) plus suppression behavior on a second call. Evidence under `docs/verification/phase_02B_20/test_results.txt`.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace, 12807 lines exact).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 1b358aa6a55a52f831f756ac4f1aef6c6ff779fe` (PASSED).

- **Phase 2B.21 Verification (APK Update Handling)**:
  - `templates/index.html`: APK update checking feature safely disabled by returning early in `_checkAppUpdate`. APK updates will be installed manually.
  - `miru-mobile/.../ApkUpdateManager.java`: Native Android UI strings translated to English.
  - Background keep-alive guide updated with note: `(menu names vary by device)`.
  - Device installation: Pending.
  - Preservation checks: Exact 12,807 line count maintained. Logic flow verified: `_checkAppUpdate` returns early.
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 06293db9f52566094e985f0d3fafae71711c0dc3` (PASSED).

- **Phase 2B.22 Verification (Native Android Notification UI Translation)**:
  - `MiruConnectionService.java` & `NotificationReplyReceiver.java`: Translated connection status, notification channels, quick-reply action/label, and background-reply feedback messages to English.
  - Verification harness: Mobile notification test suite (12/12 passed) and APK update harness executed in Node (all assertions passed).
  - Android build/device check: Build not required; Java string resources validated.
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 06293db9f52566094e985f0d3fafae71711c0dc3` (PASSED).

- **Phase 2B.23 Verification (Android Capture and Startup UI Translation)**:
  - `ScreenCaptureService.java`: Translated notification channel name/description, paused notification, active notification, and Stop action to English.
  - `MainActivity.java`: Translated local service startup failure error fallback message to English.
  - Preservation checks: Notification IDs, channel IDs, foreground service types, MediaProjection flows, request codes, and backend error handling preserved intact.
  - Test suite check: 12/12 passed (`tests/test_mobile_notification_memory_ui.py`). Android build/device rendering checked via static analysis of Java source and passing test assertions.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 3ea036c` (PASSED).

- **Sora Local Chat Checkpoint & Loopback HTTP Support Verification**:
  - `templates/index.html`: Restored missing closing brace in `_handleApkUpdateClick` try/catch block.
  - `tests/test_owner_ai_config_frontend.py`: Restored original inline JS syntax test assertion using `new Function('(function(){' + require('fs').readFileSync(0, 'utf8') + '})()');`, confirming it validates inline scripts and rejects invalid JS.
  - `ai_config.py`: Added explicit HTTP support for loopback inference servers (`localhost`, `127.0.0.1`, `[::1]`) across configuration save, connection test (`ping_tier`), and runtime requests (`get_tier_client`), while preserving HTTPS handling for remote providers.
  - Test suite check: All 34 `ai_config` tests passed, all 9 frontend tests passed (and regression suite of 933 tests verified).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 46da5a11eb644cc6986bf60d5c312501990b671f` (PASSED).
- **Sora Fast Local Chat Performance Milestone & Benchmark Verification**:
  - `templates/index.html`: Exposed Fast Local Chat toggle in system settings UI with clear tool/image routing explanations.
  - `tests/test_user_settings.py`: Updated settings policy test to verify default, image fallback, and setting toggle without keyword guessing.
  - `scripts/benchmark_chat.py`: Implemented multi-turn synthetic benchmark through real Flask `/api/chat` route, reporting median send-to-history times and direct latencies, with strict nonzero exit on failure.
  - Test suite check: All 54 focused tests passed successfully.
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 7387da6` (PASSED).

- **Phase 2B.20 Verification (Android Native & Desktop Pet Display Copy & Sora Branding Pass)**:
  - `ApkUpdateManager.java`: Updated installation permission prompt and update download notification title to Sora.
  - `MainActivity.java`: Updated local backend startup error fallback to Sora.
  - `MiruPythonRuntime.java`: Updated local runtime error fallback message to Sora.
  - `ScreenCaptureService.java`: Updated notification channel name and service description to Sora.
  - `MiruConnectionService.java`: Updated connection and message notification channel names, descriptions, reply action labels, and fallback titles to Sora.
  - `NotificationReplyReceiver.java`: Updated notification reply fallback and sender title to Sora.
  - `templates/pet.html`: Updated default pet character fallback name (`_charName`) to Sora.
  - Preservation checks: Package IDs (`com.miru.companion`), notification channel IDs (`miru_connection`, `miru_messages`, `miru_screen_observation`), storage keys/paths, API contracts, bridge names, and upstream attribution preserved. Internal `MiruProfileStore` exceptions verified as non-UI-facing.
  - Test suite check: 54/54 focused platform and desktop pet tests passed successfully (`tests/test_android_embedded_shell.py`, `tests/test_linux_pet.py`, `tests/test_linux_launcher.py`, `tests/test_desktop_header_controls.py`, `tests/test_dmg_brand_assets.py`).
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 603176d8cad991232aab21db8e7355c9147cfe14` (PASSED).

- **Phase 2B.21 Verification (Desktop Pet, Sign-In, Voice Tooltips & Clear-All Confirmation Pass)**:
  - `templates/pet.html`: Set document language to English (`lang="en"`) and translated chat-error fallback (`'Unknown error'`).
  - `templates/index.html`: Translated embedded invite-code sign-in screen, voice-input tooltips, and clear-all-records confirmation modal.
  - `core.py`: Translated clear-all confirmation text (`_CLEAR_ALL_CONFIRM_TEXT = "Clear All"`) and associated backend error messages.
  - `tests/test_auth_delete.py`: Added and verified `test_clear_all_records_confirmation` ensuring incorrect input remains blocked and correct input succeeds.
  - Test suite check: 96/96 focused tests passed across user settings, auth/delete, Android embedded shell, Linux pet, and invitation flows.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 603176d8cad991232aab21db8e7355c9147cfe14` (PASSED).

- **Phase 2B.22 Verification (Backend-Only English Translation and Sora Branding)**:
  - `app.py`, `ai_config.py`, `core.py`, `auth.py`: Translated user-facing backend messages (invite-code validation, login/session errors, setup errors, provisioning errors, journal errors, chat validation, and model-connection fallbacks) to natural English and Sora branding.
  - Preservation checks: Routes, JSON fields, status codes, authentication, stored identifiers, and Clear All confirmation behavior preserved intact.
  - Test suite check: All focused unit tests (`test_invitation_direct_login.py`, `test_ai_config.py`, `test_chat_error_copy.py`, `test_local_single_device_mode.py`, `test_client_provisioning.py`, `test_chat_preflight_routing.py`) passed successfully.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 1e3a76ea8237efb832dd876a23a754a17e873bfc` (PASSED).

- **Phase 2B.23 Verification (Backend Copy Cleanup and Benchmark Error Detection)**:
  - `app.py`, `core.py`, `scripts/benchmark_chat.py`: Translated blank-message chat error in `app.py` (`"Please enter a message"`), updated image description failure copy (`"(Image description failed)"`) and proactive trigger image tag (`"[Image: ...]"`) in `core.py`, and updated benchmark failure detection in `scripts/benchmark_chat.py` to correctly flag English fallbacks while preserving valid error-containing replies.
  - Preservation checks: HTTP status codes, response fields, authentication, stored identifiers, and character config names preserved intact.
  - Test suite check: 25 focused unit tests passed (`test_chat_error_copy.py`, `test_companion_bootstrap.py`, `test_chat_preflight_routing.py`). Synthetic tests for benchmark failure detection passed successfully.
  - Git diff check: PASS (clean whitespace, exact diff statistics).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py ed994c453de159bfcbd4f9d8f5dfa09e1e7fb4f6` (PASSED).

- **Phase 2B.24 Verification (English Main Chat Prompts and Provider Diagnostics)**:
  - `prompt.py`, `agent_behavior.md`: Translated main chat memory retrieval preflight prompt (`_CHAT_PREFLIGHT_PROMPT`), shared agent behavior rules (`agent_behavior.md`), and provider setup/connection error diagnostics (`_get_ai_runtime_or_raise`, `_format_ai_call_error`) to natural English and Sora branding.
  - Preservation checks: Prompt contracts, JSON keys, enum values, tool names, memory paths, retrieval limits, routing decisions, image markers, and Sora branding preserved intact.
  - Test suite check: 61 focused unit tests passed (`test_chat_preflight_routing.py`, `test_chat_error_copy.py`, `test_companion_bootstrap.py`, `test_ai_config.py`, `test_chat_archive_and_consolidate.py`).
  - Git diff check: PASS (clean whitespace, exact diff statistics).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 2093cbf2d9285cc9b20939f02772cc9636b586aa` (PASSED).

- **Phase 2B.25 Verification (English Main Chat System Prompt Translation)**:
  - `prompt.py`: Translated assembled chat instructions and headings in `_build_agent_system_prompt()` (`prompt.py`) covering identity, conversation mode, relationship context, memory system, image messages, tool guidance, and authenticity rules to natural English and Sora branding. Translated `build_proactive_agent_user_message()` output instructions.
  - Preservation checks: Character data, runtime contracts, memory paths, tool names, reactive/proactive mode distinction, and persona safety checks fully preserved.
  - Test suite check: 83/83 tests passed (`test_chat_preflight_routing.py`, `test_chat_error_copy.py`, `test_companion_bootstrap.py`, `test_ai_config.py`, `test_chat_archive_and_consolidate.py`, `test_agent_modes_attention.py`, `test_care_engine_persona.py`).
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py c648620bb4b15807d56c2cc237b1ca5648b5f9bd` (PASSED).

- **Phase 2B.26 Verification (Proactive Backend Prompts and Chat Image Compatibility)**:
  - `prompt.py`: Translated `_PROACTIVE_RESOURCE_PLANNER_PROMPT` and `_PROACTIVE_DELIVERY_PREFLIGHT_PROMPT` to English while preserving JSON schemas, enums, tool policies, memory paths, and conditional routing logic.
  - Image message handling: Aligned prompt instructions with actual emitted markers (`[图片：...]`, `[Image: ...]`, `[图片]`) and failure sentinels (`(图片识别失败)`, `(Image description failed)`, etc.).
  - Character-neutral phrasing: Replaced hardcoded "Miru living with the user" with `{cfg.name} living with {user_label}`.
  - Focused checks: Added unit tests verifying image formatter / system prompt compatibility and proactive planner / gatekeeper contracts.
  - Test suite check: 85 tests passed across agent modes, attention, chat image history, preflight routing, and care engine persona suites.
  - Git diff check: PASS.
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 21aab14a6373e31f63498b7638c5ba24ea3c104c` (PASSED).

- **Phase 2B.27 Verification (English Emotion Prompts and Image Guidance Correction)**:
  - `prompt.py`: Corrected chat image instructions to separately specify usable description tags (`[图片：...]`, `[Image: ...]`), bare tags (`[图片]`, `[Image]`), and failure sentinels (`(图片识别失败)`, `(Image description failed)`). Strengthened compatibility tests in `tests/test_agent_modes_attention.py`.
  - `prompt.py`, `memory_prompts.py`: Translated user emotion annotation prompts (`EMOTION_CHAT_PROMPT`, `EMOTION_SCREENSHOT_PROMPT`, rules, judgment guidelines) and companion emotion evaluation prompt (`_build_miru_emotion_prompt()`) to natural English.
  - Test suite check: 49 unit tests passed across emotion, image-history, agent-mode, and attention suites.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 7f731cef51c4c6e33d63f7b41896a4797a65cf1b` (PASSED).
- **Phase 2B.28 Verification (English Chat Memory and Persona Writer Prompts)**:
  - `memory_prompts_v3.py`: `SLOT_WRITER_SYSTEM_PROMPT`, `PERSONA_WRITER_SYSTEM_PROMPT`, and chat message builder headings/instructions/empty-state labels translated to English with Sora/Miru branding. Screen-based writers (`ScreenSlot Writer`, `ScreenSemanticGate`) preserved untouched.
  - Preservation checks: Pydantic schemas, JSON keys, enum values, size limits, write/merge rules, and caller contracts preserved.
  - `git diff --check`: PASS.
  - Test suite check: 180/180 unit tests passed across slot writer, persona writer, attention, and chat preflight suites.
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 7c229d9ca1fba140b1eb8782b023c3f2841ecfc4` (PASSED).

- **Phase 2B.29 Verification (English Screen Memory Prompts and Writer Contract Repair)**:
  - `memory_prompts_v3.py`: Translated `SCREEN_SEMANTIC_GATE_SYSTEM_PROMPT`, `SCREEN_SLOT_WRITER_SYSTEM_PROMPT`, and builder-sent strings to English with Sora/Miru branding; supported `miru_name` character configuration in chat and screen memory writers; repaired empty-input contract for `call_screen_slot_writer()` returning `ScreenSlotWriterOutput(skipped_reason="empty observation")` without making LLM calls.
  - Preservation checks: Observation text and stored memories in original language; Pydantic models (`NewSlotMeta`, `IntegrationSpec`, `SlotWrite`, `SlotWriterOutput`, `BlockUpdate`, `PersonaWriterOutput`, `NewCommitment`, `ScreenSlotWriterOutput`, `ScreenSemanticGateOutput`), JSON keys, sizes, enums, thresholds, limits, routing, capture behavior, and write rules strictly preserved.
  - Test suite check: Focused test suites (`tests/test_slot_writer_v3_schema.py`, `tests/test_persona_writer_v3_schema.py`, `tests/test_screen_semantic_gate.py`, `tests/test_attention_life_scenarios.py`, `tests/test_chat_preflight_routing.py`) passed successfully (70/70 passed).
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `python3 scripts/check_history_append_only.py 6ff34c0081cc687b92de66d795b7860b148c3405` (PASSED).

- **Phase 2B.30 Verification (Finish Memory Writer Translation and Configured Naming)**:
  - `memory_prompts_v3.py`: Translated `SCREEN_SEMANTIC_GATE_SYSTEM_PROMPT` and gate message builder strings (`# Current Observation`, `# Recent Observation History`, `# Recent Post-Gate Writer Outcome Summary`, `# Current Uncompleted DDLs`, `(None)`) to natural English with Sora/Miru branding. Parameterized slot writer, persona writer, screen slot writer, and screen semantic gate system prompts with `{MIRU_NAME}`.
  - `sleep_agent.py`, `core.py`: Wired `miru_name` from character config into `call_persona_writer`, `call_screen_semantic_gate`, and `call_screen_slot_writer`.
  - Preservation checks: Pydantic schemas, JSON contracts, extraction rules, size limits, routing, capture behavior, and upstream extraction behavior strictly preserved.
  - Test suite check: Focused test suites (`tests/test_screen_semantic_gate.py`, `tests/test_care_engine_v3.py`, `tests/test_care_engine_persona.py`) passed successfully (17/17 passed).
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `python3 scripts/check_history_append_only.py 34f7d87a88cc3f3688653009448e0ae44b050d57` (PASSED).

- **Phase 2B.31 Verification (English Memory Curator Prompts)**:
  - `memory_prompts_v2.py`: Translated `CURATOR_PLANNER_SYSTEM_PROMPT`, `CURATOR_EXECUTE_MERGE_PROMPT`, `CURATOR_EXECUTE_EDIT_PROMPT`, and `CURATOR_EXECUTE_DELETE_PROMPT` to natural English with Sora/Miru branding (`{MIRU_NAME}` parameterization).
  - `curator.py`: Wired `miru_name` from character configuration into `call_curator_planner`, `call_curator_execute_merge`, `call_curator_execute_edit`, and `call_curator_execute_delete`.
  - Preservation checks: Planner merge/edit/delete/no-op criteria, executor self-checks, type A/B delete placement & value checks, Pydantic validation schemas, JSON keys, enum values, slot IDs, limits, and file operations strictly preserved.
  - Test suite check: Focused curator unit test suites (`test_curator.py`, `test_curator_auto.py`, `test_curator_collision_override.py`, `test_curator_lifecycle.py`, `test_curator_v35_targeted.py`, `test_cost_routing.py`) passed successfully (43/43 passed).
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `python3 scripts/check_history_append_only.py 9fd7136dc7eb4e99d3197e4138272e18853136b9` (PASSED).

- **Phase 2B.32 Verification (English Memory Append, Compaction, and Merge Prompts)**:
  - `memory_prompts_v2.py`: Translated Pass 4 append prompts (`PASS4_APPEND_SYSTEM_PROMPT` and `PASS4_APPEND_USER_TEMPLATE`), daily compactor prompts (`SLOT_DAILY_COMPACTOR_SYSTEM_PROMPT` and `SLOT_DAILY_COMPACTOR_USER_TEMPLATE`), and legacy slot merge rewrite prompts (`LEGACY_SLOT_MERGE_SYSTEM_PROMPT` and `LEGACY_SLOT_MERGE_USER_TEMPLATE`) to natural English.
  - Configured character naming (`miru_name` / `{MIRU_NAME}`) integrated across Pass 4, daily compactor, and legacy merge prompts with `_load_miru_name()` helper.
  - Preservation checks: All JSON schemas, enums, limits, paths, retry behavior, file write contracts, and literal references to `## 近期记录` preserved intact.
  - Test suite check: 85/85 passed across curator, Pass 4, slot daily compactor, slot writing, and cost routing suites (`tests/test_curator*.py`, `tests/test_slot_daily_compactor.py`, `tests/test_pass4_summary_truncate.py`, `tests/test_route_with_slot_write.py`, `tests/test_cost_routing.py`).
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 253579ed147462bd542f43c03bbe948bc417da79` (PASSED).

- **Phase 2B.33 Verification (English Journal Prompts and Memory Template Corrections)**:
  - `memory_prompts_v2.py`: Translated remaining slot maintenance request templates (`LEGACY_SLOT_MERGE_USER_TEMPLATE`, `PASS4_APPEND_USER_TEMPLATE`, `SLOT_DAILY_COMPACTOR_USER_TEMPLATE`) to natural English and restored character units (`characters`).
  - `prompt.py`: Translated `_build_diary_reformat_prompt()` and chat message type labels to natural English.
  - `journal.py`: Translated journal generation system instructions and context section headers/labels, describing reflective voice without promising journal inaccessibility; kept storage, access control, schedules, and existing entries unchanged.
  - Preservation checks: Configured names, source text, dates, output JSON schema fields, and journal narrative voice preserved intact.
  - Test suite check: 61/61 passed across journal, slot daily compactor, Pass 4 memory append, summary truncation, and curator pipelines.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `python3 scripts/check_history_append_only.py f4428a4b306c65fb12d9d9f7d225c91d7deec31e` (PASSED).

- **Phase 2B.34 Verification (English Bundled Persona and Journal Fallbacks)**:
  - `soul.md`: Translated prose and prompt hint values into natural English with Sora as the default character name, preserving parser headings, hint keys, and relationship-stage lookup compatibility.
  - `journal.py`: Translated empty-day journal title, mood label, narrative, and Markdown export labels (`Date`, `Mood`, `Journal`, `Highlights`, `Statistics`, stats labels).
  - Preservation checks: Configured character loading, prompt rendering, journal schema, and backward compatibility with custom personas preserved intact.
  - Test suite check: 34/34 passed across journal, emotion prompt, care engine persona, and persona writer test suites.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `python3 scripts/check_history_append_only.py 61b5d7713d74c85196ad6f988f2a9b4d29933936` (PASSED).

- **Phase 2B.35 Verification (Backend Localization Closeout)**:
  - `journal.py`: Corrected empty-day journal title (`A quiet day (Weekday)`) and narrative to be grounded purely in lack of recorded activity and rest/reflection, avoiding claims about screen observation, user whereabouts, or absence reasons.
  - `core_memory.py`: Translated core memory compression prompts, rules, and seed text (`persona_seed`, `human_seed`).
  - `prompt.py`: Translated emotion annotation prompt request text and empty-state labels (`(No emotion records today)`, `(None)`, `(No distinct content in screenshot)`).
  - Preservation checks: Configured character names, existing memory, filenames, limits, initialization behavior, enum values, validation, and injected chat/screenshot summaries preserved intact.
  - Test suite check: 50/50 passed across journal generation, core memory limits, emotion prompts, attention engine, and care & presence suites.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `python3 scripts/check_history_append_only.py 82600573077e8d48f3d34a40eded4003a5749cbf` (PASSED).

- **Phase 3.1 Verification (Controlled Local Chat Benchmark Baseline)**:
  - `scripts/benchmark_chat.py`: Updated benchmark script to send messages through Flask `POST /api/chat` and confirm replies via `GET /api/chat/history` using test client and local single-device authentication (`auth.get_or_create_local_single_device_user()`).
  - `tests/test_benchmark_chat.py`: Added focused harness tests verifying successful request routing, history matching, and fallback error string detection.
  - Benchmark Execution & Blocker: Command `python3 scripts/benchmark_chat.py` documented; local Ollama blocker noted (service inactive during test execution, resulting in connection refusal; mock tests verified harness logic).
  - Test suite check: Benchmark unit tests passed successfully.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `python3 scripts/check_history_append_only.py 199a046051219f2c394f283119023482488ca659` (PASSED).

- **Phase 3.1A Verification (Verify Fast Mode and Match Benchmark Runs)**:
  - `scripts/benchmark_chat.py`: Added explicit setting and read-back verification of `local_text_chat_enabled` through authenticated `/api/user-settings` route for the disposable benchmark user.
  - `tests/test_benchmark_chat.py`: Added unit tests verifying setting persistence, policy mode resolution (`reactive_fast` vs `v4_pro`), and reply matching.
  - Benchmark Execution & Blocker: Command `python3 scripts/benchmark_chat.py` documented; local Ollama connection error handling verified.
  - Test suite check: 47/47 passed across benchmark, chat routing, companion bootstrap, and user settings test suites.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `python3 scripts/check_history_append_only.py 9c943ebd063040469cc58213ec81cd7d7c182b93` (PASSED).

- **Phase 3.1B Verification (Verify the Benchmark Runner End to End)**:
  - `core.py`: Added `_last_resolved_chat_policy` tracking to observe policy selected within the actual background chat worker with authenticated user context.
  - `scripts/benchmark_chat.py`: Implemented genuine matched comparison using byte-identical prompt text (no timestamp suffixes), equivalent disposable history/user state, alternating execution orders across pairs (`full_first` vs `fast_first`), model warming outside timed intervals, `POST /api/chat` to `GET /api/chat/history` reply confirmation, and separate direct model latency reporting.
  - `tests/test_benchmark_chat.py`: Added comprehensive automated unit test coverage (`test_benchmark_runner_end_to_end_mocked`, `test_benchmark_failure_conditions`) verifying runner execution, mode orders, reply matching, and failure detection (wrong policy, HTTP errors, missing replies, fallback responses).
  - Test suite check: Benchmark unit tests passed successfully (`python3 -m pytest tests/test_benchmark_chat.py`).
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `python3 scripts/check_history_append_only.py 69a5c90a87abe047cc58f7f4d27dd9011828566f` (PASSED).

- **Phase 3.2B Verification (Keep Provider Credentials and Model Selections Together)**:
  - `ai_config.py`: Bound automatic model selections to their connection — discovered models tracked separately from explicit overrides (`auto_model`/`auto_model_host`), invalidated on connection change.
  - Same provider resolution for setup and runtime: `_resolve_tier()` resolves endpoint and credential as one pair; host-only updates clear stale credentials unless a replacement is supplied.
  - Treated omitted, blank, and null credentials consistently across `update_shared_config()` and `update_tier_config()`.
  - Kept discovery out of config reads and chat requests; discovery only runs during setup writes.
  - Ping persists resolved base URLs only when the tier already has an explicit tier-specific host override — no tier override created for shared settings.
  - Test suite check: 43/43 passed across `tests/test_ai_config.py` and `tests/test_shared_provider.py`.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `python3 scripts/check_history_append_only.py 5735c90f90e579274e3ff8bcb39b051172c0a8ab` (PASSED).

- **Phase 3.2C Verification (Provider Credential Binding and Owner API Regression)**:
  - `ai_config.py`: Unified endpoint and credential resolution using `_resolve_tier()`; removed shared-key fallback for tier overrides; restored owner PATCH compatibility (preserving saved keys on blank/omitted updates, supporting explicit `clear_api_key`); limited shared discovery to inheriting tiers.
  - Added regression test `test_discovery_exact_endpoint_and_key` verifying exact endpoint and credential passed to discovery.
  - Test suite check: 50/50 passed across `tests/test_owner_ai_config.py`, `tests/test_shared_provider.py`, and `tests/test_ai_config.py`.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `python3 scripts/check_history_append_only.py bc8d464616a46a90c0a926e96a30d0b189c8d9f4` (PASSED).

- **Phase 3.2D Verification (Prevent Credential Reuse After Endpoint Change)**:
  - `ai_config.py`: Implemented robust effective API base URL comparison (`_is_same_endpoint`) to detect endpoint changes vs same-endpoint updates (distinguishing different provider paths and preserving equivalent URL spellings).
  - Credential Protection: Same-endpoint updates (blank/omitted/null keys) preserve saved credentials; different-endpoint updates without a new replacement key clear saved credentials (`api_key = ""`) to prevent credential reuse after an endpoint change. Explicit clearing supported via `clear_api_key: true`.
  - Model Invalidation: Automatic model selections are invalidated when the connection changes.
  - Test Suite Check: 52/52 tests passed successfully across `tests/test_shared_provider.py`, `tests/test_ai_config.py`, and `tests/test_owner_ai_config.py`.
  - Git diff check: PASS (clean whitespace, zero unexpected deletions).
  - History Prefix Integrity: Enforced by `scripts/check_history_append_only.py c4b9f4e9e9e6dff11463a9739b4b50a1a79fac74` (PASSED).

- **Phase 3.3 Verification (Isolated Local Chat Benchmark and Ollama Baseline)**:
  - `scripts/benchmark_chat.py`: Refactored to lazy-import app modules (`_import_app_modules()`) before creating disposable `DATA_DIR`, keeping module imports free of app startup and filesystem side effects; added equivalent starting history/state per measured turn; added robust `try...finally` cleanup of disposable `DATA_DIR` on success and failure.
  - `tests/test_benchmark_chat.py`: Added `test_benchmark_data_isolation_and_disposable_dir` verifying that authentication, settings, chat history, and background writes stay strictly under the disposable directory.
  - Benchmark Execution & Blocker: Command `.venv/bin/python scripts/benchmark_chat.py` documented; live Ollama comparison recorded as blocked by inactive Ollama service (`ConnectionError` at `127.0.0.1:11434`).
  - Test suite check: 70/70 passed across benchmark, user settings, ai config, and shared provider suites.
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `python3 scripts/check_history_append_only.py 70b52dcd2488f03124dd6d174e9374e4a30c67fc` (PASSED).

- **Phase 3.3A Verification (Finish Benchmark Isolation and Run Ollama)**:
  - `scripts/benchmark_chat.py`: Implemented fresh disposable user state per turn (`create_fresh_disposable_user`) and history isolation verification via `GET /api/chat/history` before each turn.
  - `tests/test_benchmark_chat.py`: Fixed test setup to ensure all test writes stay strictly in temporary directories (`storage.DATA_DIR`, `auth._BASE_DATA_DIR`).
  - Reporting: Added separate reporting for full-mode and fast-mode medians and individual timings (`direct_full`, `sora_full`, `direct_fast`, `sora_fast`).
  - Benchmark Execution & Blocker: Attempted `.venv/bin/python scripts/benchmark_chat.py`; recorded blocker (Ollama server offline at `127.0.0.1:11434/v1`).
  - Test suite check: 4/4 benchmark tests passed (70/70 total regression tests passed).
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `python3 scripts/check_history_append_only.py 18c26403bf25d2fae3d2e9a972bb949c53b9a2d7` (PASSED).

- **Phase 3.3B Verification (Measure Live Local Chat)**:
  - Ollama Status: `ollama list` confirmed `qwen2.5:1.5b-instruct` installed and active at `127.0.0.1:11434`.
  - Live Execution: Executed `.venv/bin/python scripts/benchmark_chat.py` successfully. All 4 benchmark turns passed (Overall Success: True) with verified policy resolution (`v4_pro` vs `reactive_fast`) and exact saved replies.
  - Timings & Medians Reported:
    - Full Mode Direct — Individual: `[5.54s, 106.90s]` | Median: `56.22s`
    - Full Mode Sora Send-to-History — Individual: `[39.45s, 450.80s]` | Median: `245.12s`
    - Fast Mode Direct — Individual: `[97.83s, 128.39s]` | Median: `113.11s`
    - Fast Mode Sora Send-to-History — Individual: `[55.21s, 120.39s]` | Median: `87.80s`
  - Test suite check: Benchmark run succeeded (Overall Success: True).
  - Git diff check: PASS (zero unexpected deletions, clean whitespace).
  - History Prefix Integrity: Enforced by `python3 scripts/check_history_append_only.py 5dd707a0084833bf6c0d6c0bb247c23b485ed9f1` (PASSED).

- **Phase 3.4 — Local Chat Latency Diagnosis**
  - Focused tests: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. /tmp/sora-phase-34-venv/bin/python -B -m pytest -p no:cacheprovider -q tests/test_benchmark_chat.py tests/test_chat_preflight_routing.py tests/test_chat_error_copy.py tests/test_agent_modes_attention.py`. Exit 0, 38 passed.
  - Live run: `PYTHONDONTWRITEBYTECODE=1 MIRU_CLIENT_CONFIG_PATH=/tmp/sora-phase-34-unused-launcher.json /tmp/sora-phase-34-venv/bin/python -B -u scripts/benchmark_chat.py --timing`. Exit 0, all 4 turns passed with recorded worker policies and exact saved replies.
  - Send-to-history medians: full mode 337.85 s, fast mode 339.99 s. Direct Ollama medians: 56.03 s and 91.74 s. See the [Phase 3.4 record](phases/PHASE_03_04.md) for the matched turns and measurement limits.

- **Phase 3.5 — Compact Fast Local Chat**
  - Focused tests: `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. /tmp/sora-phase-34-venv/bin/python -B -m pytest -p no:cacheprovider -q tests/test_fast_local_chat.py tests/test_benchmark_chat.py tests/test_chat_preflight_routing.py tests/test_chat_error_copy.py tests/test_agent_modes_attention.py tests/test_user_settings.py`. Exit 0, 61 passed, two pre-existing Pillow warnings.
  - Live fast samples: `PYTHONDONTWRITEBYTECODE=1 MIRU_CLIENT_CONFIG_PATH=/tmp/sora-phase-34-unused-launcher.json /tmp/sora-phase-34-venv/bin/python -B -u scripts/benchmark_chat.py --timing --fast-only`. Exit 0, 2/2 replies saved. Individual times 3.18 s and 3.06 s, median 3.12 s. Both made one model request.
  - The live samples did not remeasure full mode. See the [Phase 3.5 record](phases/PHASE_03_05.md) for the pilot timeout and comparison limits.

- **Phase 4.1 — Offline Push-to-Talk Transcription Backend**
  - Command: `SORA_TEST_VOICE_MODEL_DIR=/tmp/sora-phase-41-model/vosk-model-small-en-us-0.15 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. /tmp/sora-phase-34-venv/bin/python -B -m pytest -p no:cacheprovider -q -rP tests/test_voice_input.py tests/test_local_single_device_mode.py tests/test_chat_error_copy.py`. Exit 0, 41 passed.
  - The real authenticated endpoint transcribed a synthetic English recording exactly in 2.25 s including model loading. A silence sample returned an empty transcript. Python socket connections were blocked during both requests. Real microphone capture was not exercised.

- **Phase 4.2 — Offline Speech Synthesis for Saved Replies**
  - Command: `SORA_TEST_VOICE_MODEL_DIR=/tmp/sora-phase-41-model/vosk-model-small-en-us-0.15 SORA_TEST_PIPER_MODEL_PATH=/tmp/sora-phase-42-model/en_US-ljspeech-medium.onnx PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. /tmp/sora-phase-34-venv/bin/python -B -m pytest -p no:cacheprovider -q -rP tests/test_voice_input.py tests/test_local_single_device_mode.py tests/test_chat_error_copy.py`. Exit 0, 50 passed.
  - Real Piper 1.8.0 produced a non-silent 2.84 s mono WAV in 1.42 s. The suite covered caller-scoped reply lookup, unauthenticated access, cleanup on synthesis failure, and real offline Vosk transcription. Playback was not exercised.

- **Phase 4.3 — Verify a Complete Offline Voice Turn**
  - Opt-in test: `SORA_TEST_VOICE_TURN=1 SORA_TEST_VOICE_MODEL_DIR=/tmp/sora-phase-41-model/vosk-model-small-en-us-0.15 SORA_TEST_PIPER_MODEL_PATH=/tmp/sora-phase-42-model/en_US-ljspeech-medium.onnx PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. /tmp/sora-phase-34-venv/bin/python -B -m pytest -p no:cacheprovider -q -rP tests/test_voice_input.py::test_complete_offline_voice_turn`. Exit 0, 1 passed.
  - Pipeline stages: transcription 1.48 s, chat 12.63 s, synthesis 2.03 s. Total 16.14 s, WAV length 6.15 s. Device capture and speaker playback were not exercised.
  - The separate focused regression returned 50 passed. See [Phase 4.3](phases/PHASE_04_03.md) for the command and reproduction notes.

- **Phase 4.4 — Local Delivery Styles for Spoken Replies**
  - Command: `SORA_TEST_PIPER_MODEL_PATH=/tmp/sora-44-model/en_US-ljspeech-medium.onnx PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=. /tmp/sora-44-venv/bin/python -B -m pytest -p no:cacheprovider -q -rP tests/test_voice_input.py tests/test_local_single_device_mode.py tests/test_chat_error_copy.py`. Exit 0, 57 passed, 2 optional tests skipped.
  - Real Piper produced valid non-silent WAVs in all three styles. Audio durations were 2.91 s neutral, 3.42 s warm, and 2.72 s playful. See [Phase 4.4](phases/PHASE_04_04.md) for test scope and handoff.

## Phase 4.5 — Offline Wake Phrase Detection

67 focused tests passed and one optional Ollama integration test was skipped. Real Vosk recognized the target and rejected similar phrases, longer utterances, and silence in synthetic samples. The API checks covered authentication, upload and duration limits, cache policy, and preservation of empty chat history. See [Phase 4.5](phases/PHASE_04_05.md) for the command and limits.

## Phase 4.6 — On-request Camera Input Backend

135 focused tests passed, and one optional Ollama voice-turn test was skipped. Camera checks covered authentication, still-frame validation, EXIF rotation and metadata removal, loopback target enforcement, redirect refusal, busy handling, and unchanged user files after a completed request. A real HTTP exchange with a loopback test vision server also passed. Real model inference and device capture remain pending. See [Phase 4.6](phases/PHASE_04_06.md).

## Phase 4.7 — Real Local Vision Smoke Test

17 camera tests passed with the live model enabled. The two Flask requests took 61.69 s and 50.44 s and preserved the caller's files and empty chat history. The broader regression run had 135 passes and two opt-in skips. Device capture and general vision performance remain untested. See [Phase 4.7](phases/PHASE_04_07.md).

## Phase 6.1 — Shared Memory Backend Audit

97 focused tests passed. Two simulated devices shared the same Markdown file, core memory, and slot through the real Flask handlers. A separate account and an unauthenticated request could not read the owner's Markdown. The checks covered both invited and existing local accounts. Physical Android pairing and LAN transport remain untested. See [Phase 6.1](phases/PHASE_06_01.md).

## Phase 4.8 — Personality and Voice Backend Review

73 tests passed, including the real Vosk-to-Ollama-to-Piper turn in 19.04 s and WAV output for all three Piper pacing presets. Source review confirmed active character context in both chat modes and the omission of durable core memory in fast chat. See [Phase 4.8](phases/PHASE_04_08.md).

## Phase 4.9 — Compact Core Memory

39 focused tests passed, with one live check excluded and two existing Pillow warnings. The separate live Ollama test passed for two accounts with different remembered facts. Each turn used one model attempt and no preflight. See [Phase 4.9](phases/PHASE_04_09.md).

## Phase 4.10 — Bundled Sora Persona and Dialogue

73 tests passed, one optional live-memory test was skipped, and 11 legacy warnings were recorded. The live fast-chat sample identified Sora as an AI companion, accurately denied camera access in text-only mode, and honored a request for quiet. See [Phase 4.10](phases/PHASE_04_10.md).

## Phase 4.11 — Local Voice Samples

17 focused synthesis tests passed. All three sample files were generated by the authenticated Flask route and decoded as non-silent 22,050 Hz mono PCM16 WAVs. Owner playback and voice preference remain pending. See [Phase 4.11](phases/PHASE_04_11.md).

## Phase 4.12 — Expressive Offline Voice Audition

The offline Silencio-2 audition produced nine valid non-silent WAVs using four bundled voices. The five-scene process peaked at 862 MiB RSS. The same-line neutral and angry files differ. Emotional quality and speaker preference await owner listening. See [Phase 4.12](phases/PHASE_04_12.md).

## Phase 4.12A — Female Voice Audition

Generated 12 takes and verified three matched audition reels from female voice references. The offline render completed with a socket-denying audit hook, and all reels decoded at 24 kHz mono PCM16. Owner preference remains pending. See [Phase 4.12A](phases/PHASE_04_12A.md).

## Phase 4.13 — Supertonic 3 Audition

The offline CPU run produced 12 44.1 kHz PCM takes with no clipped raw samples. Vosk detected the literal word “angry” in all three tagged anger takes. Owner listening and provider selection remain pending. See [Phase 4.13](phases/PHASE_04_13.md).

## Phase 4.14 — NeuTTS-2E Emotion Comparison

Five valid offline WAVs carried identical spoken words, as checked by Vosk. Token generation took 10.05–19.09 s per short take on the laptop CPU. The angry waveform was gain-adjusted before PCM output to avoid clipping. Owner listening remains pending. See [Phase 4.14](phases/PHASE_04_14.md).

## Phase 4.15 — Qwen VoiceDesign

The offline render produced a 7.12-second, unclipped WAV in 56.16 seconds. The transcript matched the script apart from apostrophe normalization. Owner listening, broader emotional coverage, and speaker consistency across turns remain pending. See [Phase 4.15](phases/PHASE_04_15.md).

## Phase 4.16 — Approved voice backend

83 focused tests passed, six optional live tests skipped, and two existing Pillow warnings were recorded. An authenticated reply from local Ollama was saved in 23.71 seconds. The real voice route rendered it in 62.85 seconds as a 3.60-second, 24 kHz mono PCM16 WAV. Device playback remains pending. See [Phase 4.16](phases/PHASE_04_16.md).

## Phase 4.17 — Resident Vulkan voice

64 focused tests passed and six optional tests skipped. The live route returned two valid offline WAVs from a single warmed worker, in 24.97 and 28.53 seconds. Both sets of spoken words were verified locally. See [Phase 4.17](phases/PHASE_04_17.md).

## Phase 4.18 — Longer audition and Vulkan timing

The standalone run produced 20 seconds of non-clipping 24 kHz mono PCM16. Two timed short replies per setting measured synthesis latency. The 256-node option's short WAVs matched the default configuration byte for byte. Vosk returned most of the long script, with two word-level discrepancies. See [Phase 4.18](phases/PHASE_04_18.md).

## Phase 4.19 — Qwen replay and emotion reel

65 focused tests passed and six optional tests skipped. Seven byte-identical replies replayed in 1.37 milliseconds median through the authenticated Flask endpoint. The first synthesis took 23.18 seconds for 3.68 seconds of audio. The 86.00-second audition combines thirteen PCM takes, with nonzero samples and no clipping in all source WAVs. See [Phase 4.19](phases/PHASE_04_19.md).

## Phase 4.20 — Same-line Chatterbox Nano audition

Model checksums, isolated dependency checks and offline rendering passed. Four standalone WAVs were intelligible in Vosk and had no clipped samples. The 16.96-second reel awaits the owner's listening judgment. See [Phase 4.20](phases/PHASE_04_20.md).

## Phase 4.21 — Varied Nano dialogue

The standalone offline audition and decoder trials exited 0. All eight audition WAVs decode without clipping. The 33.80-second reel and timestamped listening guide are ready for owner review. Vosk recovered the question in both floating-point benchmark variants and missed it in both int8 variants. See [Phase 4.21](phases/PHASE_04_21.md).

## Phase 4.22 — Liquid Audio offline trial

Publisher model checksums and loopback isolation passed. The four-thread successful conversation examples took 7.21 and 10.77 seconds to reach the estimated smooth audible start. The same short input took 9.39 seconds with two threads. The female TTS-only test reached 3.26 seconds for smooth audio input from finished text. The audition files passed WAV and clipping checks. See [Phase 4.22](phases/PHASE_04_22.md).

## Liquid Audio tone comparison

The two offline runs finished successfully. The 45.06-second WAV passed PCM, non-silence and clipping checks. The playful prompts yielded an unrelated refusal and a literal response respectively. Listen to assess tone. See [Phase 4.22](phases/PHASE_04_22.md#follow-up-tone-comparison).

## Short-turn Liquid Audio latency

The isolated CPU run exited 0. Estimated smooth audible starts were 0.96–3.17 seconds for standalone TTS, 3.70–7.09 seconds for text-input chat and 3.70–7.35 seconds for spoken-input chat. These fixture measurements do not include microphone or playback hardware latency. See [Phase 4.22](phases/PHASE_04_22.md#short-turn-latency-comparison).

## Phase 4.23 — Liquid transcription bridge

The paired offline benchmark completed six replies. Vosk finalization after the input ended took 46–157 ms. The text bridge yielded an estimated smooth audible start of 7.64–16.15 seconds. Six non-silent PCM WAVs were verified. See [Phase 4.23](phases/PHASE_04_23.md).

## Phase 4.24 — Liquid Vulkan comparison

The corrected offline run exited 0 and returned 12 verified WAVs. Logs show 17 of 17 model layers on the Intel HD 620 and a Vulkan audio decoder with CPU fallback. CPU and Vulkan median smooth audible starts were 10.94 and 39.44 seconds. `PYTHONPATH=. .venv/bin/python -B -m pytest tests/test_voice_input.py -q` returned 40 passed and 6 skipped. See [Phase 4.24](phases/PHASE_04_24.md).

## Phase 4.25 — Liquid Android benchmark

The ARM64 build and three phone benchmark runs exited 0. All 18 WAVs passed format, non-silence and duration checks, with zero near-full-scale samples. Synthetic harness checks covered order, saved transcripts, output persistence and refusal to overwrite previous results. CPU affinity was corrected and recorded for the final run. Temporary phone files, processes and forwards were cleaned up. Committed timing and device evidence is in `docs/verification/phase_04_25/`. Live microphone, speaker latency, interruption, Sora context integration and all-day performance remain unverified. See [Phase 4.25](phases/PHASE_04_25.md).

## Phase 4.26 — Live voice prototype

The owner confirmed hearing the reply to the recognized microphone phrase `how are you today`. Buffered playback began 2.97 seconds after capture/recognition. The corrected synthetic capture test preserved the full known fixture. Active speech cancellation took 0.010 seconds and the next turn succeeded. Real pseudo-terminal Enter and quit tests exited 0. Focused regression returned 59 passed and 6 skipped, exit 0. The virtual environment passed pip consistency checks. Test processes, forwards and virtual audio devices were closed. Evidence is in `docs/verification/phase_04_26/`. Longer-response starvation, the two-second goal and full Sora context integration remain unresolved. See [Phase 4.26](phases/PHASE_04_26.md).

## 2026-11-20 — Phase 4.27: persona, memory and voice

Real synthetic recognized-input checks passed Sora identity, saved jasmine-tea preference, newly supplied Juniper fact and restart recall through local Qwen, Motorola Liquid inference, PipeWire playback and existing history. Four forced-text probes completed; pronunciation/perceptual voice approval is pending. Reasoning cancellation: 0.0009 s; playback cancellation: 0.064 s; neither saved history, and a subsequent turn completed. Targeted regression: 128 passed, 7 skipped, 2 legacy return-value warnings, exit 0. Exact numeric evidence and automated output are in docs/verification/phase_04_27/. Reproducible device check: scripts/verify_live_voice_context.py. Build: bash scripts/build_liquid_voice_runner.sh /mnt/data/Companion/sora-liquid-audition (exit 0, patch already-applied path verified). Python compilation, shell syntax, pip check and secret scan passed. Owned phone/ADB resources were cleaned and the temporary Ollama service stopped. Human microphone capture was not retested this phase. Two-second latency is unmet and long playback can starve.

Legacy-test qualification: two pytest wrappers emit return-value warnings and do not assert every standalone result. Earlier disposable baseline/current standalone comparisons both returned 81/104, with the same 23 index cases failing. An earlier unisolated legacy run pruned one real journal index link; it was restored from the surviving journal filename, with original wording unverified. Journal contents were untouched. See phase documentation for the incident and recovery record. User memory, credentials, raw diagnostic logs and recovery backups are excluded from publishing.

## 2026-11-20 — Phase 4.28: latency controls

146 passed, 7 skipped, 2 existing tuple-return warnings, exit 0, using the phase's documented targeted command. Cold one-token prefill: 16.85 s with no saved history. Four real brain/phone/PipeWire turns passed identity, saved-fact and restart recall, with playback starts 3.88–7.13 s after recognized input and zero estimated gaps in that run. Fixed-sentence comparisons verify identical PCM hashes across buffer policies. A later short probe showed an estimated gap; larger streaming buffers also failed to guarantee continuity. Optional complete buffering eliminated generation waiting in its test but delayed long playback to 17.32 s; default long streaming remains unchanged. No two-second or universal smoothness claim.

Actual CLI replay used disposable DATA_DIR, real Vosk, startup warmup, phone inference, playback and report writing; exit 0, exactly one exchange saved. Misrecognition changed the input meaning, documented in the phase record. Python compilation and CLI help passed. Evidence is docs/verification/phase_04_28/. Standalone legacy scripts were not rerun against production data, and earlier test limitations are preserved in Phase 4.27.

Final checks: repository secret scan and history-prefix check against e7cfccf passed. Phone runner lock and ADB forward were absent after tests; the owned temporary Ollama service was stopped. Model caches remain for reuse. No autostart was enabled.

## 2026-11-20 — Phase 4.29: experimental streaming

168 targeted tests passed, 7 skipped, 2 existing tuple-return warnings, exit 0. Final real controlled comparisons had matched text and prefill outside timing: whole starts 4.92/5.33 s; sentence starts 2.09/3.31 s, both before brain completion. Sentence completion was slower (24.42/25.61 s versus 15.31/15.94 s), with estimated gaps and possible repetition. This is not quality approval or a two-second live-conversation result; mode stays opt-in. Four final real memory checks passed. Cancellation stopped both workers in 0.041/0.092 s, saved no messages, and a subsequent completed turn saved one exchange.

Earlier generic-context speech exceeded its audio limit; failed probes and the corrected explicit-context probe are retained in phase evidence. Native output modality/PCM reset was repaired and the Android target rebuilt successfully. Clean pinned-source patch reconstruction matched all four built sources exactly. Compilation and CLI help passed. Full standalone legacy tests and human microphone capture were not rerun; prior limitations remain. Evidence is docs/verification/phase_04_29/; synthetic audition WAVs and private logs remain in the external recovery directory.

Final checks: source secret scan and history-prefix checks passed. Owned phone runner lock and ADB forward were removed; the temporary Ollama service was stopped. Verified model caches remain. No autostart or upstream publication was performed.

## 2026-11-20 — Phase 4.30: continuous speech context

188 targeted tests passed, 7 skipped, 2 existing tuple-return warnings, exit 0. Two real matched pairs had identical text, actor context and generated PCM hashes across whole/continuous modes. Continuous starts: 2.87/2.46 s; whole starts: 5.07/6.46 s. Continuous completion: 13.35/12.56 s versus 16.47/15.87 s. This is a small warm-cache fixture, not a general two-second conversation result; estimated gaps persist. Four real memory checks passed and the known failed short utterance completed with identical whole/continuous waveform.

Native guards rejected unknown, oversized, empty-final, duplicate and post-final input while retaining subsequent waveform parity. After fixing a transport-thread deadlock and boundedly retrying a cleanup-time HTTP 409, real reasoning/playback cancellation took 0.092/0.178 s, saved no messages and allowed a fresh completed exchange. Native rebuild, clean pinned-source patch reconstruction, reverse-check, Python compilation and CLI help passed. Human microphone capture, acoustic timing, perceptual approval and the full standalone legacy suite were not claimed. Evidence: docs/verification/phase_04_30/. External recovery contains fixed synthetic WAVs and private diagnostic logs, excluded from Git.

Final checks: source secret scan and append-only history checks against a1c2dd2 passed. The owned phone session lock and ADB forward were absent after testing, and the temporary Ollama service was stopped. Model caches remain for reuse; no autostart was enabled.

## 2026-11-21 — Phase 4.31 digital playback

96 targeted tests passed. Python compilation and pip dependency checks passed. Synthetic calibration returned zero added time in two clean tests and 0.53 seconds with a deliberately delayed producer. Nine phone profiles used identical generated PCM per fixture. Short monitor measurements confirmed added playback time in three of four runs. Long streaming captures were inconclusive. The fully buffered long control matched with zero added time between anchors and a 20.97-second pipe start. Evidence and native backbone timings are in docs/verification/phase_04_31/.

## 2026-11-21 — Phase 4.32 Motorola CPU profiles

104 targeted tests passed. Python compilation, CLI help, whitespace and append-only history checks passed. Playback calibration detected about 0.57 seconds of deliberately inserted delay. Ten short and two long phone trials completed with identical reference PCM hashes per fixture. Short same-mask runs had 1.25–1.92 seconds of added monitor time. Both long alignments were inconclusive. Phone lock, USB forward and virtual sinks were removed. Summaries are under docs/verification/phase_04_32/.

## 2026-11-21 — Phase 4.33 voice evaluation

104 targeted regression tests passed. The diagnostic Android build completed, both Liquid fixtures retained exact reference PCM, and the existing phone binary was restored and health-checked. Native timings identified backbone prefill/decode and token sampling as larger measured costs than detokenization. Piper passed the stock CPU synthesis check and a network-restricted repeat. Three virtual playback tests with real local chat replies matched with zero added monitor time between anchors. Evidence is under docs/verification/phase_04_33/. Microphone and subjective quality remain pending.

## 2026-11-21 — Phase 4.34 expressive voice audition

The config and three model assets matched upstream hashes. Python compilation and pip dependency checks passed. Three Kiki takes finished before the six-minute test limit. Verified the two comparison transcripts and the joined 15.22-second WAV. The timed takes produced 3.80–6.12 seconds of speech in 99.28–131.84 seconds. The streaming probe did not run. See docs/verification/phase_04_34/.

## 2026-11-22 — Phase 4.42 Gwen streaming

Matched native timings, eight holdout renders, and real USB PCM delivery were verified on the Motorola. The 256-frame manifest generated by the project utility matches the benchmark profile. Whisper tiny.en returned the same word edit count for stock and optimized holdout speech. The warmed worker rejects malformed input and stays usable. Results and limitations are in PHASE_04_42.md.

The Android worker compiled with warnings treated as errors. The manifest utility preserved a pre-existing output file. All 16 USB holdout requests met the 1.2-second speech startup target after a one-time warmup. The existing chat benchmark and Liquid voice regression suites passed 43/43.

## 2026-11-22 — Phase 4.45 Liquid reference integrity

All three Liquid replies completed. Verified PCM16 mono at 24 kHz, duration 42.5 s and exact joined PCM. The approved local copy matches the audition byte for byte. A live microphone-to-speaker run remains pending. See PHASE_04_45.md.

## 2026-11-22 — Phase 4.46 Liquid phone baseline

Five stock turns returned distinct replies. The experimental build produced byte-identical PCM for two different inputs and local recognition returned only sound. Stopped the trial and verified phone lock and USB forward cleanup. The approved reel SHA-256 is unchanged. Targeted tests returned 122 passed and 6 skipped. See PHASE_04_46.md.

## 2026-11-22 — Phase 4.47 voice timing and recognition

Verified pinned model weights, local PCM output, continuity estimates and Whisper transcriptions. Four-thread Sopro preserved 81/81 words with a 2.61–7.76 s estimated start. LuxTTS needed 2.16–4.97 s and produced 6 recognition edits in 52 words. Exact approved reference checksum passed. See PHASE_04_47.md.

## 2026-11-22 — Phase 4.48 cached native voice

Verified the release checksum, isolated loopback runs, reference cache hits and five complete replies for each profile. Four threads reached 1.2 s in three of five tests. Whisper tiny.en found two edits in 81 words. Verified the 24.80-second audition and retained the exact approved Liquid reel.

## 2026-11-22 — Phase 4.49 Sopro conversation verification

Verified the Sopro completion contract, dry CLI options, local Ollama inference, PipeWire playback and disposal of synthetic account data. The replay started playback 8.62 s after recognition. Microphone trials started playback at 4.34 s and 4.28 s after recognition with two estimated gaps each. Available results exclude valid speech-end latency because the microphone reached its capture limit. See PHASE_04_49.md.

## 2026-11-22 — Phase 4.50 phone input verification

Verified portable scrcpy checksum, USB microphone PCM, local recognition, one completed replay exchange and cleanup. Sopro began laptop playback 5.91 s after recognition, with two estimated gaps. This was a recording replay, so live microphone latency is unverified.

## 2026-11-22 — Phase 4.51 live Motorola microphone verification

The cue prompted a live phone turn through the direct PCM pipe. Sora recognized “I had a long,” generated a local reply and saved one exchange in disposable storage. The run exited successfully. Timing metadata reports 5.93 s from estimated speech end to playback submission and one estimated gap. Confirmed capture and test process shutdown, temporary sound device removal and zero ADB forwards. See PHASE_04_51.md.

## 2026-11-22 — Phase 4.52 voice pipeline diagnostics

Two paced synthetic turns generated local replies and saved one temporary exchange each. Measured 7.53–9.16 seconds to playback submission. Five fixture probes isolated early cutoff from recognition errors. Whisper preserved final words on complete captures but took 1.63–2.36 seconds to decode the 1,200 ms variants. Regression results were 160 passed, 6 skipped. See PHASE_04_52.md and verification/phase_04_52.

## 2026-11-22 — Phase 4.53 Sopro playback verification

Six matched local trials saved exact replies in disposable history. Reliable virtual monitor alignment showed an extra 1.74–2.63 seconds of playback delay for the longer split replies. Offline recognition found no word edits across either set. The focused regression suite returned 29 passed. See PHASE_04_53.md and verification/phase_04_53.

## 2026-11-23 — Phase 4.54 short voice benchmark

All six turns saved the exact exchange in disposable storage. Playback started in 3.66–6.68 seconds. Five monitor alignments were reliable and small buffer changes did not reduce the two largest measured delays. Whisper recognized all expected words in monitor output. The regression subset passed 46 tests. See PHASE_04_54.md.

## 2026-11-23 — Phase 4.55 Motorola playback verification

Android logged three completed lines. Offline recognition recovered every expected word. First PCM submission took 15.76, 13.16, and 12.11 seconds. The owner rated the phone delivery “perfect.” See PHASE_04_55.md and verification/phase_04_55.

## 2026-11-23 — Phase 4.56 Motorola performance

The two- and three-thread native runs each generated three complete lines with matching PCM hashes and correct words. Two Qwen-to-phone synthesis tests started virtual playback in 3.47–3.59 seconds from recognized text with no measured added monitor delay. Source and binary hashes and profile failures are captured in the phase evidence. See PHASE_04_56.md.

## 2026-11-23 — Phase 4.57 voice timing verification

Four reply pairs measured usual and brief prompts, with median starts of 3.40 and 3.34 seconds. Android speaker timing was 6.62 seconds for synthetic input and 6.88 seconds for the live input. The live player drained its reply with zero reported underruns and the owner confirmed delivery. Regression results were 126 passed and 6 skipped. See PHASE_04_57.md.

## 2026-11-23 — Phase 4.58 recognition and output verification

Both synthetic runs recognized the same words. The live Whisper turn preserved the phrase, drained through the Motorola speaker and measured 7.02 seconds with one underrun. Regression results were 126 passed and 6 skipped. Phone session cleanup and history integrity were verified. See PHASE_04_58.md.

## 2026-11-23 — Phase 4.59 latency and draft safety

Seven prototype tests and 126 voice regressions passed, with six regression skips. Estimated synthetic speaker onset was 5.79 seconds for ordinary handling and 5.86 seconds for early preparation. Both runs produced identical PCM and zero underruns. Warm first-PCM pairs were 4.96 to 5.30 and 5.01 to 4.83 seconds. No live microphone was used. See PHASE_04_59.md and verification/phase_04_59.

## 2026-11-23 — Phase 4.60 native Sopro startup profile

Confirmed all 18 PCM hashes against the previous Motorola replay. The stock first request took 6.57 s to first PCM and the five-repeat warm median was 1.88 s. In the detailed warm build acoustic generation took a median 0.98 s. 11 voice regressions passed. See PHASE_04_60.md and verification/phase_04_60.

## 2026-11-23 — Phase 4.61 Motorola acoustic startup

Eight graph-cache pairs and four affinity pairs produced identical PCM. The affinity comparison saved 0.43 s at median first PCM. Speaker medians were 2.48 and 2.15 s with underruns still reported. The relevant voice regressions passed 11/11. See PHASE_04_61.md and verification/phase_04_61.

## 2026-11-23 — Phase 4.62 Motorola continuity and full-turn verification

The primed player with the 0.75-second buffer had zero underruns in both fixed-text checks and all four whole-turn replays. All turns yielded the same transcript, reply and PCM. Median post-speech speaker onsets were 6.90 and 6.49 seconds. Voice regressions returned 86 passed and six skipped. See PHASE_04_62.md and verification/phase_04_62.

## 2026-11-23 — Phase 4.63 Motorola first-sentence delivery

Two matched synthetic pairs kept identical reply words and saved one complete exchange each. Both sentence-mode runs had underruns, while both whole-reply controls reported zero. Voice regressions returned 64 passed. See PHASE_04_63.md and verification/phase_04_63.

## 2026-11-23 — Phase 4.64 complete reply timing

All 24 Qwen responses matched within their prompt. Four threads won all eight paired timing comparisons. Two Motorola pairs produced identical PCM and zero underruns. The faster profile measured a 6.28-second median after speech. 73 regression tests passed. See PHASE_04_64.md and verification/phase_04_64.

## 2026-11-23 — Phase 4.65 Ollama terminal voice and sustained replay

All six final phone replies drained with zero reported underruns. The median speaker onset was 6.78 seconds after fixture speech. Recall was correct and all 12 history messages persisted within the disposable run. Regression tests returned 125 passed and six skipped. See PHASE_04_65.md and verification/phase_04_65.

## 2026-11-23 — Phase 4.66 phone-only voice feasibility

On-phone speaker onset ranged from 5.14 to 8.00 seconds, with a 5.77-second median. All five outputs drained without underruns, and the ten saved history messages matched the turn records. Regression tests returned 91 passed and six skipped. See PHASE_04_66.md and verification/phase_04_66.

## 2026-11-24 — Phase 4.67 Android direct audio screening

The three timed capped responses delivered speech-level PCM in 4.91–7.71 seconds, with a 7.44-second median. The reassurance turn produced no audio and recall was not confirmed. Regression tests returned 51 passed. See PHASE_04_67.md and verification/phase_04_67.

## 2026-11-24 — Phase 6.2 private pairing and shared memory

Verified single-use pairing on the Motorola, same-account note persistence, exact synthetic recall, owner settings isolation and live revocation. The test restarted the backend and phone test client processes. 106 focused tests passed. See PHASE_06_02.md and verification/phase_06_02.

## 2026-11-24 — Phase 6.3 shared memory over private Wi-Fi

Android accepted the supplied certificate authority and rejected untrusted and mismatched certificates. The same note and the Juniper recall survived process restart over direct Wi-Fi. Revocation blocked the phone. 112 focused tests passed. See PHASE_06_03.md and verification/phase_06_03.

## 2026-11-24 — Phase 6.4 persistent Android pairing

A new Motorola process recovered the encrypted pairing profile. The client rejected a replacement CA and wrong hostname, accepted a renewed certificate from the original CA and removed its profile on revocation. 29 backend regressions passed. See PHASE_06_04.md and verification/phase_06_04.

## 2026-11-24 — Phase 6.5

The Motorola accepted the laptop CA and fingerprint. A substituted CA, invalid fingerprint and oversized file were rejected before redemption. The same grant then paired successfully. The existing TLS, persistence and revocation checks passed again. Focused pytest reported 29 passed. See [device evidence](verification/phase_06_05/android-trust-import.json).

## 2026-11-24 — Phase 6.6

The real laptop command issued a code and listed the Motorola after pairing. Revocation cleared the phone profile and left the laptop account working. 57 focused tests passed. See [device evidence](verification/phase_06_06/pairing-management.json).

## 2026-11-24 — Phase 7.1

46 focused tests passed. In a direct HTTPS test with the Motorola, notes crossed devices, survived the backend restart and remained readable from the laptop after phone revocation. See [device evidence](verification/phase_07_01/notes-wifi.json).

## 2026-11-24 — Phase 7.2

48 focused tests passed. The Motorola rejected stale edits and deletes, applied current revisions, and lost mutation access after revocation. See [device evidence](verification/phase_07_02/notes-revisions-wifi.json).

## 2026-11-24 — Phase 7.3

39 focused tests passed. Verified cross-device note commands, revision conflicts, the absence of note contents from chat history, and revoked phone rejection. See [device evidence](verification/phase_07_03/note-commands-wifi.json).

## 2026-11-24 — Phase 7.4

27 focused tests passed. The Motorola retrieved both draft types, dismissed one, and lost access on revocation. Restart cleared the pending queue. See [device evidence](verification/phase_07_04/phone-drafts-wifi.json).

## 2026-11-24 — Phase 7.5

39 focused tests passed. A separately packaged Android build confirmed both draft types, successful dismissal, preserved pairing after 404, and cleanup of the revoked profile. See [device evidence](verification/phase_07_05/native-drafts-wifi.json).

## 2026-11-24 — Phase 7.6

41 focused tests passed. The Motorola retrieved both types of laptop chat draft, dismissed one, and lost access after revocation. See [device evidence](verification/phase_07_06/draft-commands-wifi.json).

## 2026-11-24 — Phase 8.1

Verified the four built-in registrations, proactive schema and handler membership, and empty MCP configuration in a disposable data directory. 45 focused tests passed. See [Phase 8.1](phases/PHASE_08_01.md).

## 2026-11-24 — Phase 8.2

63 focused tests passed. A disposable loopback backend verified proposal persistence across a process restart. The built-in registry remained unchanged. See [Phase 8.2](phases/PHASE_08_02.md).

## 2026-11-25 — Phase 8.3

65 focused tests passed. The disposable loopback run confirmed digest matching, stable retries and restart persistence. See [Phase 8.3](phases/PHASE_08_03.md).

## 2026-11-25 — Phase 8.4

66 focused tests passed. The disposable loopback verification returned the expected Unicode checklist for the approved version and left chat history empty. See [Phase 8.4](phases/PHASE_08_04.md).

## 2026-11-25 — Phase 8.5

67 focused tests passed. A disposable loopback workflow confirmed restart persistence, stale write rejection and successful invocation of only the restored version. See [Phase 8.5](phases/PHASE_08_05.md).

## 2026-11-25 — Phase 8.6

73 focused tests passed. Verified CLI submission, review, approval, execution, disablement across restart and restoration of the exact version. See [Phase 8.6](phases/PHASE_08_06.md).

## 2026-11-25 — Phase 8.7

75 focused tests passed. Verified the preview through CLI subprocesses and a disposable loopback backend. Android standalone behavior remains unverified in this phase. See [Phase 8.7](phases/PHASE_08_07.md).

## 2026-11-25 — Phone-first phase 1

64 focused tests passed. The Motorola recovered the same local note and revision in a new app process without a laptop backend. The test used Python 3.11 and omitted SSH provisioning. See [phone evidence](verification/phase_phone_01/local-notes.json).

## 2026-11-25 — Phone-first phase 2

106 focused tests passed. Both debug APK signatures verified. The standard APK contains arm64 Python 3.12. The physical retest remains pending. See [Phone-first phase 2](phases/PHASE_PHONE_02.md).

## 2026-11-25 — Phone-first phase 2 Motorola verification

The full-app Motorola smoke test exited 0. A new app process returned the same local note and revision with no connection to the laptop backend. See [physical test evidence](verification/phase_phone_02/full-app-local-notes.json).

## 2026-11-25 — Phone-first phase 3

101 focused tests passed. The Motorola generated all five app replies and recalled the same fact after restart. Median saved-reply time was 3.84 seconds. See [timings](verification/phase_phone_03/motorola-text-chat.json).

## 2026-11-27 — Phone-first phase 4 — Completed Android chat turns

Offline Android debug build and four matched device pairs passed. Same saved response in both modes for every pair. Median dispatch to saved reply was 2.194 seconds batched and 0.653 seconds completed. Focused automated suite passed 71 tests with five legacy warnings. See [phase commands and evidence](phases/PHASE_PHONE_04.md).

The chat-state safety-net comparison returned the same two outdated Chinese copy assertions on the starting checkpoint and the working version, with four tests passing in each run. Model preflight was stubbed for both runs.

## 2026-11-27 — Phone-first phase 5 — Embedded app voice timings

The synthetic Motorola run completed and verified recall of blue, saved-text parity, and speaker drain for five turns. The microphone stayed closed. Four replies had zero underruns and the recall reply had nine. The focused suite passed 94 tests with six skips. See [phase commands and evidence](phases/PHASE_PHONE_05.md).

## 2026-11-27 — Phone-first phase 6 — Short spoken replies

The offline APK and both five-turn Motorola replay passes completed. Spoken audio matched saved reply text, and both modes recalled blue. The microphone stayed closed. The focused suite passed 72 tests with one optional live Ollama test skipped. See [phase commands and evidence](phases/PHASE_PHONE_06.md).

## 2026-11-27 — Phone-first phase 7 — Push-to-talk prototype

The synthetic fixture and owner microphone turn reached the Motorola speaker. Unauthenticated and silent input checks passed. The live recording missed the exact phrase. The device cleanup and 79 focused automated tests passed, with six skips. See [phase commands and evidence](phases/PHASE_PHONE_07.md).

## 2026-11-27 — Phone-first phase 8 — Paired recognition check

Three prerecorded and three live paired comparisons completed. Tiny recognized six of six phrases, while Base recognized five of six. All live replies drained with zero underruns. The focused suite passed 74 tests with six skips. See [phase commands and sanitized evidence](phases/PHASE_PHONE_08.md).

## 2026-11-27 — Phone-first phase 9 — First voice reply warmup

The offline APK and four matched Motorola sessions completed. Native logs confirmed prompt cache reuse. Warmup left chat history empty, all four sessions retained recall and all eight replies had zero underruns. The microphone stayed closed. The focused suite passed 50 tests with one skip. See [phase commands and evidence](phases/PHASE_PHONE_09.md).

## 2026-11-27 — Phone-first phase 10 — Warmup on voice-screen entry

The debug APK and final Motorola run passed. The early short press left history empty. After warmup the test recognized the owner's phrase exactly, saved one exchange and played the reply with zero underruns. The focused suite passed 80 tests with seven skips. See [phase commands and evidence](phases/PHASE_PHONE_10.md).

## 2026-11-27 — Phone-first phase 11 — App-owned Android voice runtime

The Android debug APK and physical process ownership checks passed. One synthetic turn played with zero underruns. Leaving the screen and force-stopping the app removed the verified worker processes and listeners. The focused suite passed 40 tests with one skip. See [phase commands and evidence](phases/PHASE_PHONE_11.md).

## 2026-11-28 — Phone-first phase 12 — Model import and unplugged voice

The build and 65 focused tests passed. The phone rejected the invalid archive and accepted the verified pack. Both microphone turns played with zero underruns. The collector's one-turn assumption prevented exact timing attribution for the unplugged turn. See [phase evidence](phases/PHASE_PHONE_12.md).

## 2026-11-28 — Phone-first phase 13 — Per-turn Android voice timing

The rebuilt APK installed in place and the saved profile reopened. All 40 focused tests passed. The matched microphone turns carried distinct USB and battery tags and played without underruns. [Phase evidence](phases/PHASE_PHONE_13.md)

## 2026-11-28 — Phone-first phase 14 — Shorter playback buffer

Two nine-reply playback passes completed without underruns and preserved waveform fingerprints. The live 500 ms turn started in 3.532 seconds, recognized the phrase exactly and had zero underruns. All 20 focused tests passed. See [phase evidence](phases/PHASE_PHONE_14.md).

## 2026-11-28 — Phone-first phase 15 — Sentence overlap experiment

The warmed matched fixture completed in both modes with zero underruns. Overlap added a 2.14-second gap. The second fixture failed validation, so this experiment has limited coverage. All 29 focused tests passed. The qualified APK was restored. [Phase evidence](phases/PHASE_PHONE_15.md)

## 2026-11-28 — Phone-first phase 16 — Daily-use voice recovery

The offline APK built and installed successfully. Both device restart checks created fresh sessions while preserving the exact existing history. All 41 focused tests passed. Permission-denial interaction remains pending. [Phase evidence](phases/PHASE_PHONE_16.md)

## 2026-11-29 — Phone-first phase 17 — Conversation and memory review

The APK built and installed successfully. Automated Motorola UI checks verified both views against the account APIs and confirmed unchanged saved history. All 18 focused tests passed. [Phase evidence](phases/PHASE_PHONE_17.md)

## 2026-11-29 — Phone-first phase 18 — Permission and interruption recovery

The final installed APK passed denial, Home and screen-off device checks. The ten-message history remained intact. The focused suite passed 74 tests with six skips. [Phase evidence](phases/PHASE_PHONE_18.md)

## 2026-11-29 — Backend phase 19

Isolated DATA_DIR, PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_core_memory_edits.py tests/test_core_memory_limits.py tests/test_shared_memory_backend.py tests/test_persona_writer_state.py tests/test_persona_writer_v3_schema.py tests/test_fast_local_chat.py tests/test_auth_delete.py: exit 0, 83 passed, 1 optional live-model skip. Real Flask tests verified authentication, validation, revision conflicts and cross-account isolation. Fresh subprocess verified saved data; injected rename failure preserved prior bytes. No live Android/LLM verification; replica sync and global forgetting remain unfinished.

## 2026-11-29 — Backend phase 20

Disposable DATA_DIR pytest run covering pending memory, shared account API, persona state, core memory, authentication deletion and bugfix regressions: exit 0, 90 passed, 1 deselected. Verified real subprocess crash/recovery and account-isolated Flask status/retry. Initial broader run: 93 passed, 1 failed (existing test_atomic_json_write checks the wrapper instead of its unchanged helper), six legacy warnings. Storage implementation has no diff against starting checkpoint c7d7b84. At-least-once replay and downstream persona reset limitations remain documented; no Android deployment claim.

## 2026-11-29 — Backend phase 21

Disposable DATA_DIR + PYTHONPATH=. .venv/bin/python -m pytest -q tests/test_persona_writer_state.py tests/test_core_memory_edits.py tests/test_pending_memory.py tests/test_shared_memory_backend.py tests/test_core_memory_limits.py tests/test_persona_writer_v3_schema.py tests/test_care_engine_persona.py tests/test_auth_delete.py tests/test_local_single_device_mode.py tests/test_android_embedded_shell.py tests/test_fast_local_chat.py: exit 0, 138 passed, 1 optional live-model skip. Verified actual worker callback handling of failure and new arrivals, persisted backoff and account-scoped status. Phase 20 known baseline storage-wrapper test failure remains documented separately. Push attempt failed on unavailable HTTPS authentication; no remote synchronization claim.

## 2026-11-29 — Backend phases 22–24

Disposable DATA_DIR/PYTHONPATH=. combined pytest command in docs/verification/backend_22_24/EVIDENCE.md: exit 0, 179 passed, 1 optional live-model skip. New tests include 20 protocol, 9 authenticated API and 3 owner CLI cases. Actual two-process localhost HTTP/auth/core-storage/CLI qualification exited 0 and saved sanitized http_qualification.json. Initial sandbox bind restriction used an authorized local-only execution; a replay-source fixture and overly exact cache-header assertion were corrected. Python compilation and CLI help passed. No Android/GUI/voice/model execution or complete-account-sync claim.

### Backend 22–24 publication

Local implementation checkpoint 5003c68; origin push exit 128, HTTPS authentication unavailable. No successful publication or remote HEAD match claimed. Working tree was clean before adding this publication record.

## 2026-11-29 — Backend phase 25

Exact commands in docs/verification/backend_25/EVIDENCE.md. Final isolated pytest exit 0: 200 passed, 1 optional live-model skip. Dataset and core separate-process HTTP/CLI qualification each exited 0; reports saved as http_qualification.json and core_compatibility.json. Tested notes paging/revisions, slot and journal twins, interruption/owner-edit recovery, index recovery, deletion replay, malformed records, symlink/traversal rejection and peer revocation. Compilation, CLI help and whitespace checks passed. Initial nonexistent test_journal_generation.py command exited 4 with no tests run, then corrected. No installed-device/model/global-forgetting or automatic-transport claims.

### Backend phase 25 publication status

Local implementation checkpoint b1334ab. GIT_TERMINAL_PROMPT=0 git push origin main: exit 128, GitHub HTTPS authentication unavailable. Publication remains pending; no successful remote verification claimed.

## 2026-11-29 — Backend phase 26

Commands in docs/verification/backend_26/EVIDENCE.md. Selected isolated pytest: exit 0, 231 passed, 1 optional skip. Focused CLI follow-up: exit 0, 6 passed after correcting direct import path. Real TLS qualifier exit 0: separate loopback processes, actual owner binding and sync CLI, bidirectional four-dataset exchange, wrong CA/hostname rejection, offline local work, restart/retry, reviewed conflicts and revocation. Sanitized report saved. Compilation/help and targeted secret scans passed. Physical phone/LAN, native integration, models and automatic background sync remain untested/outside this phase.

### Backend phase 26 publication status

Implementation checkpoint 8758fbc. Origin push exit 128, HTTPS username/credential unavailable with terminal prompts disabled. Publication remains pending; no remote synchronization claim.

## 2026-11-30 — Backend phase 27

Commands in docs/verification/backend_27/EVIDENCE.md. Selected pytest exit 0: 251 passed, 1 optional live-model skip. Real TLS/CLI qualifier exit 0; actual invitation and CA fingerprint tools, enrollment/private output, replay/overwrite refusal, wrong-fingerprint and hostname rejection, no early memory transfer, fresh-process resume without extra credential issuance, and four-dataset sync verified. Compilation, help, targeted secret and whitespace checks passed. No hardware/native/model/background-service claim; sanitized report only.

### Backend phase 27 publication status

Local implementation checkpoint 4a57d6e. Origin push exit 128: missing GitHub HTTPS username/credential with terminal prompts disabled. Publication remains pending; no remote synchronization claimed.

## 2026-11-30 — Backend phase 28 verification

Selected isolated pytest exit 0: 284 passed, 1 optional live-model skip. After tightening malformed HTTP handling and validating status counts, final targeted pytest exit 0: 74 passed. Real disposable TLS qualifier exit 0: three offline attempts exhausted with private status, restart/retry converged, retained conflicts reported needs_review, revoked credential stopped at attempt one of five, wrong certificate/hostname rejected, four datasets transferred. Cancellation, status without network, safe control-file permissions and concurrent-run exclusion covered in tests. Commands/results: docs/verification/backend_28/EVIDENCE.md. No physical phone/LAN/native integration claimed; compilation/help and whitespace passed, append-only history checked before checkpoint.

### Backend phase 28 publication status

GIT_TERMINAL_PROMPT=0 git push origin main exited 128: missing HTTPS username/credential with terminal prompts disabled. Implementation checkpoint 4871822 retained locally. No successful remote publication claimed.

## 2026-11-30 — Backend phase 29 verification

Final selected isolated pytest exit 0: 115 passed, 1 optional live-model skip. Coverage includes timezone/DST correctness, account-day rollover, persisted UTC after timezone preference changes, concurrent claims/edits, stale mutations, cancellation, completed-task suppression, paired-phone consumer binding/revocation, API validation, no-model commands and same-store agent tool calls. Real HTTP qualifier exit 0 with separate backend processes and a fixture-only clock: missed due work survived restart, expired lease reclaimed with stable ID/new token, stale ack rejected, matching ack idempotent, delivered work stayed terminal after another restart. Exact commands and sanitized evidence in docs/verification/backend_29. No actual phone alarm, native notification, physical LAN or reminder replica sync verified. Compilation/help/whitespace checked; append-only history checked before checkpoint.

Phase 29 final routing refinement: ordinary memory-recall questions remain normal chat. Final reminder API suite rerun: 15 passed, exit 0; evidence in docs/verification/backend_29/final_chat_results.txt.

### Phase 29 publication result

Implementation checkpoint 2fd03ee is committed locally. GIT_TERMINAL_PROMPT=0 git push origin main exited 128 because GitHub HTTPS authentication is unavailable with terminal prompts disabled. No successful publication or matching remote hash claimed. Upstream untouched; no exposed conversation token used.

## 2026-11-30 — Backend phase 30 verification

Selected pytest exit 0: 67 passed. Includes compilation and execution of the real eight-case Java JUnit suite; direct JUnit run independently recorded 8/8 passed. SDK adapter type check compiled actual ReminderDelivery, SoraReminderClient and MiruProfileStore against Android 35 using JDK 21, exit 0 with deprecated-API compatibility notes. Offline Gradle setup initially lacked plugins, and the next attempt lacked generated Cordova variables; restored lockfile-pinned local dependencies and regenerated platform inputs, leaving tracked generated files unchanged. Subsequent task-graph inspection passed. Full native app Java/test build outcome is recorded in phase evidence; Python/voice packaging excluded. No installed-phone notification or background-delivery success claim. Prior pending commits were successfully pushed after a non-destructive merge; local/live origin HEAD matched 1b5d587.

### Phase 30 final verification boundary

Native consumer implementation is complete; full integration status is **implemented awaiting verification**. The bounded app Java build exited 124; one offline cached retry exited 1 due to uncached existing push-plugin Firebase/Kotlin dependencies. Focused source/API tests (67), Java policy tests (8) and final actual Android SDK adapter compilation passed. No APK installation, physical notification success or force-stop/reboot delivery claim. Canonical outcome: docs/verification/backend_30/android_build_results.txt. Next action remains final build/device verification for this implementation; no Phase 31 started.

### Phase 30 publication checkpoint

Implementation checkpoint e3f4f2bf7b18ef2cc791cf37f3c453b5291dc885 was pushed successfully to origin/main and matched live remote HEAD. Prior pending history is published. Native implementation remains awaiting complete APK/device verification for the documented dependency-resolution reason. The Java test evidence retained an extra blank EOF line at initial checkpoint; normalized that whitespace only, with raw output preserved outside Git, then reran whitespace/history checks. No test results or historical log entries removed.

## 2026-11-30 — Phase 30 completed verification

Full native Java build exit 0: 12 unit tests, zero failures/errors. Complete Python 3.12 APK plus instrumentation APK build exit 0. Focused backend/harness pytest exit 0: 40 passed. Actual Motorola corrected instrumentation runs: 1/1 permission/delivery case and 1/1 app-process-restart case passed. Initial test-side IllegalAccessError was repaired without altering production class visibility or behavior. Physical report verifies actual notification, denied-permission retention, cancellation, persisted receipt, changed app PID/no repeated delivery, test-package cleanup and unchanged approved voice APK. No voice private-data access or ADB forward/reverse transport. Commands/limits: docs/verification/backend_30/COMPLETION_EVIDENCE.md; report: motorola_reminders.json. Force-stop/reboot wake, deep Doze, reboot scheduling and combined daily-use APK remain outside this qualification.

### Phase 30 completed-verification publication

Checkpoint 13c8eb4b91da37febb7481b234d1e2b5fb7116e8 was committed and pushed successfully to origin/main. Live remote HEAD matched local HEAD. The Motorola qualification, safety harness, test-side classloader fix and sanitized evidence are published. Upstream untouched; no force push or persisted Git credential.

## 2026-12-01 — Phase 31 verification

58 selected tests passed, exit 0. Includes rollback after injected ledger failure, concurrency, disablement between validation and write, malformed request IDs, WAL refusal, exact-version policy and legacy API/CLI compatibility. Real disposable HTTP processes and owner CLI verified reviewed note creation, restart/retry without duplicates, preserved owner edits, disable/restore and no deleted-note resurrection. See docs/verification/backend_31/EVIDENCE.md. Compilation/help/whitespace and append-only history checked before checkpoint.

## 2026-12-01 — Phase 32 verification

68 selected tests passed; real disposable HTTP chat qualifier passed pending block, fixture-owner review/approval, real note creation, restart replay and disablement. No model configured or chat history pollution. Unit coverage includes guest/paired/query-token denial, attachment and forwarding refusal, deleted-note feedback and ordinary chat preservation. Commands/evidence: docs/verification/backend_32/EVIDENCE.md. Phase 31 origin publication matched 9c81594.

## 2026-12-01 — Phase 33 verification

Selected regression exit 0: 80 passed, 1 optional live-model skip. Real disposable HTTP/background-worker qualifier exit 0: actual registry handlers inspect/create pending proposals, reject extra approval fields and mixed-origin batches, preserve owner disablement across duplicate/restart, keep changed versions pending and create no notes. Unit coverage includes actual chat authority capture after persistence, direct owner/paired-invalid/remote transport checks and context reset. Live model tool selection, phone/native integration and UI rendering were not tested. Canonical commands/results: docs/verification/backend_33/EVIDENCE.md. Phase 32 origin publication matched b091973ee83d1329c16a90b2f720c54a01a8a9d2.

### Backend phases 31–33 publication checkpoint

Implementation checkpoints 9c81594bec592bd3fc38be1effe6a31ec5a1ef2f (note-writing skills), b091973ee83d1329c16a90b2f720c54a01a8a9d2 (explicit owner chat) and 23afe9c4ff55fd9f5b1f7d958fbf1771592fc93a (agent discovery/proposals) were pushed successfully to origin/main, each with matching live remote/local hashes. Relevant regression runs passed 58, 68 and 80 tests respectively; the last run skipped one optional live-model test. Three real disposable HTTP qualifiers passed. Historical logs preserved, secrets scanner clean, upstream untouched and no force push. Phase records and canonical evidence are in docs/phases/PHASE_BACKEND_31.md through PHASE_BACKEND_33.md and docs/verification/backend_31 through backend_33. No claim of autonomous code learning, live model tool-selection quality or combined final app completion.

## 2026-12-01 — Phase 34 qualification scope and failure

Real model baseline uses Sora system prompt and actual agent loop with only the two skill tools, disposable full-owner authentication/data and existing local Ollama. Observed server warning: input 4,442 tokens truncated to 2,050; no whole-app or phone qualification claimed. Added tests that reject model success prose without persisted proposal/tool success, wrong capability/approval/title, duplicate changes and casual side effects. Canonical commands/results: docs/verification/backend_34/EVIDENCE.md. Full agent model quality remains unverified; compact drafting follows.

Phase 34 final outcome: 30 selected tests passed; real first-case baseline timed out at 240 seconds, exit 124, with no verified proposal. Recorded honest failure summary and removed only that run's synthetic temporary account directory. No live model success claimed.

## 2026-12-02 — Phase 35 verification

88 selected tests passed, exit 0. Covers pending-only drafts, duplicate/approval/disable preservation, exact field/capability validation, unsupported and malformed output, no model call for invalid requests, guest/query-only/attachment denial, owner-authority recheck after inference, local-only actual client destination check and non-leaking model errors/timeouts. Actual Ollama qwen2.5:1.5b-instruct through authenticated POST /api/chat passed note/text/unsupported cases, producing no personal notes or chat history. Initial text malformed draft failed safely and is retained separately. Commands/evidence: docs/verification/backend_35/EVIDENCE.md. No physical phone, full companion-agent quality or voice latency claim.

Phase 35 final targeted real-model text case passed in 18.79s (exit 0), confirming the previous failure against the final actual-client destination guard. Secret scanner clean; append-only history and whitespace checks passed.

### Backend phases 34–35 publication and cleanup — 2026-12-02

Phase 34 qualification/findings checkpoint a280c1f70ce53a908f92d42e6e00f62b2bba0edc and Phase 35 implementation checkpoint c9095c88e73e06eb638d2c2a578eb479a45c78e9 were pushed successfully to origin/main with matching live local/remote hashes. The full-prompt failure remains documented; the compact local-model path passed all three real cases and the final targeted text case. 88 selected regressions passed; secret/whitespace/history checks clean. Temporary local Ollama was shut down, restoring its initial stopped state. Approved phone voice, app design and production data untouched. No upstream changes, force push or stored Git credential.

## 2026-12-02 — Phase 36 verification

71 selected pytest tests passed, exit 0; real disposable HTTP/process-restart qualifier passed, exit 0. Verified exact preview persistence, UUID/content binding, unconfirmed release denial, confirmation/digest/revision rules, one descriptor across concurrent releases/restart, cancellation/expiry, payload corruption refusal, symlink refusal, bounded active work, pending feed unaffected by finished-history paging, owner/guest/paired/query/remote access controls, model-free chat and prepare-only tool. Legacy paired draft and reminder suites passed. No phone UI launch, call or SMS test occurred. Commands/evidence: docs/verification/backend_36/EVIDENCE.md.

## 2026-12-02 — Phase 37 build verified, device check pending

Final offline APK/instrumentation build exited 0 (2m 36s). All 15 Android unit tests passed; packaged the new backend modules and verified no CALL_PHONE/SEND_SMS permission in the APK. Selected backend/harness tests: 79 passed. Frozen test artifacts and raw build logs stay in recovery/backend_37; canonical build_results.json and test_results.txt are under docs/verification/backend_37. Owner readiness for foreground device test is pending; no phone installation, external app launch or sent communication is claimed.

## 2026-12-02 — Phase 37 device verification

Physical harness exit 0 after owner readiness; each selected Android instrumentation method reported OK (1 test). Sanitized motorola_phone_actions.json records actual notification, exact native review, cancellation, stale notice blocking, profile invalidation, intercepted dial/SMS intents, no communication sent, released-state persistence/no repost after changed app process, fresh test-package cleanup and unchanged approved voice APK. Real external dialer/SMS rendering and daily voice-prototype integration remain unverified. Final APK build and 15 Android unit tests passed; 79 backend/harness tests passed. Source/packaging, secret, whitespace and append-only history checks passed. Raw logs and frozen APKs remain outside Git in recovery/backend_37.

### Backend/native phases 36–37 publication — 2026-12-02

Phase 36 checkpoint aa8d30cc8c0f6271ab140cfac06fa48afe3c82a7 and phase 37 checkpoint 2c701f205fa5c8e4ddaeacf845c4cac9312f19f7 were pushed to origin/main, each with matching live local/remote hashes. Verified 71 then 79 selected Python tests, 15 Android unit tests, complete offline APK/instrumentation builds and two successful Motorola instrumentation cases. External phone intents were intercepted; no real call/text or external app rendering was tested. Both disposable packages were removed; final read-only package check showed only the separate approved voice app. Its APK fingerprint was unchanged and private data was not accessed. Final daily-use app/voice integration and app design remain deferred. Upstream untouched; no force push or persistent Git credential. Phase records and exact next action are saved for continuation.

## 2026-12-02 — Phase 38 verification

106 selected pytest tests passed, exit 0. Real disposable HTTP/restart qualifier passed, exit 0. Python 3.12 standard-library smoke passed lookup, labelled draft confirmation and one-time release in temporary data. Coverage includes explicit opt-in confirmation, Unicode exact aliases, bounded ambiguous results, no fuzzy choice, masked lookup fields, agent ambiguity/null-query refusal, stale revision/deletion handling, import retries preserving edits/tombstones, concurrent CAS, owner/guest/paired/query/remote isolation, selected-contact clear-all removal, symlink refusal, legacy SQLite/digest migration and recipient-label tamper refusal. Canonical commands/results: docs/verification/backend_38/EVIDENCE.md. Native address-book selection, native recipient-label rendering, physical phone and live model choice were not tested or claimed.

### Backend phase 38 publication — 2026-12-02

Implementation checkpoint ed63b4a1e2801816da852733412dde1b2f569484 was pushed successfully to origin/main and matched live local/remote HEAD. 106 selected tests, real disposable HTTP/process restart qualification and Python 3.12.16 smoke passed. No actual contacts, Android provider, phone UI, model inference or communication was accessed. Native selection/import and recipient-name rendering remain phase 39; approved voice and final app design unchanged. Secret/whitespace/history checks clean; upstream untouched and no force push or persisted Git credential.

## 2026-12-02 — Phase 39 functional qualification completed

Selected-contact consent/import and name-aware phone review passed two real Motorola functional instrumentation cases using only a synthetic test provider and intercepted picker/dialer. Verified cancelled/invalid/denied/multirow refusal, account change before row access, explicit-only save, named exact-number review, durable restart and no repeat of released requests. Earlier selected suite: 97 passed; final selected regression: 74 passed; Android units: 21 passed. Offline corrected production build passed; final instrumentation-only build passed in 2m 4s. Test apps removed; approved voice APK unchanged; no real contacts, outgoing communication or voice private-data access.

The optional secure-window assertion failed on four preceding attempts and on the retained strict diagnostic. The phone did not retain the requested flag even in direct probes. Kept production flag requests, separated this extra diagnostic from required functional checks and explicitly recorded secure_window_diagnostic_passed:false. No screenshot protection is claimed and no phone settings were changed. Full evidence: docs/verification/backend_39/EVIDENCE.md. Publication pending reviewed checkpoint.

## 2026-12-02 — Phase 39 publication and phase 40 named drafts

Phase 39 checkpoint d0172baebe1d7be9e28222b1454cdeeb0b709fc3 pushed to origin/main and verified matching live remote. Upstream untouched. Its optional secure-window diagnostic remains explicitly failed; functional contact qualification passed.

Continued owner-authorized useful backend integration: exact saved-contact lookup and named call/SMS draft commands bypass the model while retaining direct local-owner authority and required native review. Single current exact match only; partial/ambiguous/missing/deleted/stale names refused. SMS payload whitespace preserved; UUID retries never retarget. 70 selected API/store tests passed, plus real disposable HTTP/process restart qualification. No Android packaging/device run or real contact/call/text access in phase 40. Approved voice and final design unchanged. Phase doc/evidence: docs/phases/PHASE_BACKEND_40.md and docs/verification/backend_40. Publication pending.

## 2026-12-02 — Verified phase 40 publication

Checkpoint 638a0c818972df03388b56f2a418441c8b91b8be pushed successfully to origin/main; live remote matched local HEAD. Phase 39 checkpoint d0172baebe1d7be9e28222b1454cdeeb0b709fc3 is included. 70 phase 40 tests and real disposable HTTP/restart qualification passed; no real contacts or communication, no new Android deployment and no approved voice changes. Secret scanner, whitespace and append-only history checks passed. Origin only, no force push, no upstream activity, Git credential held only in the temporary publisher process. Next substantial implementation is native encrypted memory-sync enrollment and explicit foreground reconnect; final app design/combined daily-use packaging remain deferred. Phase 39 screenshot protection remains unverified.

## 2026-12-02 — Phase 41 verified encrypted adapter/storage milestone

100 selected Python tests, 23 Android unit tests and the real disposable TLS protocol qualifier passed. Final offline APK repackage passed in 2m 21s after including the removed-local-trust check. Three actual Motorola instrumentation cases passed: encrypted no-backup store with non-exportable Keystore key, absence of synthetic plaintext and tamper/cross-account-key refusal; process-restart recovery; and packaged Python import with real Java callbacks/JSON summary conversion. No foreground Activity, real memory transfer, approved voice private-data access or new listener/service. Test apps removed; approved voice APK unchanged. Build hashes match physical evidence.

Scope distinction: TLS protocol was qualified with a memory-backed bridge on the laptop; Android encryption and callback packaging were qualified on the phone. This does not establish full on-device PhoneMemorySync enrollment/synchronization. That is phase 42. Forgetting a local encrypted profile explicitly does not revoke the remote credential or remove replica trust. Lost redemption response before encrypted state save still requires owner-side credential/invitation review. Mid-transfer interruption retains accepted changes; there is no whole-account rollback guarantee. Canonical evidence: docs/verification/backend_41. Publication pending.

## 2026-12-02 — Phase 41 publication confirmed

Implementation checkpoint ffac41a83e59232bf54947b92f7126ed9b29cc1c pushed successfully to origin/main and matched live remote. 100 Python tests, 23 Android unit tests, final-source real disposable TLS qualification and three actual Motorola encrypted-store/restart/Python-callback cases passed. Tested APK hashes match the recorded build. Full native enrollment/sync on the phone remains phase 42, not an accomplished phase 41 claim. Temporary test apps removed and approved voice unchanged. Secret, whitespace and append-only history checks passed; no deletions, force push or upstream activity. Git credential used only by the temporary in-memory publisher.

## 2026-12-02 — Phase 42 full native synchronization verified

50 focused tests and four actual Motorola native instrumentation cases passed using the real PhoneMemorySync adapter, embedded full-owner backend, Keystore profile and Python pinned TLS together. Verified independent replica, fingerprint refusal, all four datasets with archive/journal read-back, account/token/UI-thread/subset refusal, encrypted restart resume, explicit reconnect/new note, server revocation, removed trust and local-only profile forget. Laptop independently verified phone core content and 7 then 8 merged notes; only one scoped server device persisted across resume. Offline build passed in 2m 9s; production APK byte-identical to phase 41. No production source fix needed.

Used only synthetic disposable accounts and a uniquely allocated --no-rebind ADB reverse mapping. Tunnel removed, earlier mappings preserved, both test APKs removed, approved voice APK unchanged and private data untouched. No foreground Activity or real memory. This proves USB-assisted native interoperability, not direct Wi-Fi. Evidence: docs/verification/backend_42; next phase 43 checks private-LAN reachability/transport. Publication pending.

## 2026-12-02 — Phase 43 direct-Wi-Fi qualification completed

Owner ran the approved phone-specific wlan0/TCP 19443 allow rule. Full native qualification then passed all four device cases over private Wi-Fi; TLS peer observed the expected phone source address. Four datasets/read-back, encrypted restart/reconnect and account/token/UI-thread/subset/revocation/trust refusal passed. Reused phase 42 APKs; 52 selected tests passed. No USB tunnel, production code or real memory. Test apps/listener removed and approved voice unchanged. Owner reported removing the exact temporary rule; a credential-free post-removal probe works locally but is blocked from the phone again. Privileged firewall audit unavailable; no agent sudo/root change or bypass occurred.

Evidence: docs/verification/backend_43/motorola_wifi_sync.json, firewall_cleanup.json and attempts.json. USB remained attached for instrumentation control; no physically unplugged claim. Next useful milestone is functional native owner consent/connection controls; final visual design and approved voice stay unchanged. Publication pending.

## 2026-12-02 — Owner priority override: standalone phone first

Owner explicitly deferred Wi-Fi connection, multi-device and desktop until the phone-only companion is ready. Preserved unfinished phase 44 source/records on deferred/memory-sync-controls at 0707de4, with physical UI verification clearly incomplete. Returned active main to the phase 43 baseline so unfinished sync controls are excluded. No completed source/data was deleted and no installed app or voice configuration changed.

Updated project brief/current status/roadmap. Next identified useful milestone is Phase 45 phone-only saved-memory correction: the phone view is read-only while the revision-checked backend already exists. Start from that foundation rather than repeat voice or sync tests. Final visual design remains deferred. The old sync cable/foreground question is no longer required. This checkpoint changes project direction/documentation, not runtime behavior.

## 2026-12-03 — Phase 45 phone-local memory editor verified

32 backend tests, six qualifier safety/control tests, 26 Android units and three Motorola instrumentation cases passed. Verified exact Unicode/whitespace edits, real 409/draft preservation, cancel/review/rebase/save, empty-save/per-block clear confirmation, seeded history/archive unchanged, synthetic failed-HTTP draft retention, account-change closure and fresh-process corrected/cleared read-back. Native source changed only memory integration and the local client extension/proxy refusal; approved voice runtime/settings untouched. No Wi-Fi, peer, tunnel, microphone/model test or real owner-data access. Disposable app/test packages and detached shell logs removed; approved voice APK unchanged. Evidence: docs/verification/backend_45.

Daily voice app has not yet received the editor. Next phase 46 prepares a controlled same-package/signer update with approved voice binary preservation and private data backup; never uninstall or clear the owner app. Publication pending.

## 2026-12-03 — Phase 46 daily phone update verified

Phase 45 published as 46cf0ea. Built same-package/signer phoneprobe candidate offline in 1m 37s, preserving all 28 approved native libraries and exact model manifest. Eight updater preflight tests passed. Created a full stopped-app private backup under permission-enforcing home storage (0700/0600), verified its transfer checksum, then installed in place. Persistent private roots matched immediately after install; last 200 history entries and both core blocks matched after startup. Local voice bridge ready with normal warmup; no uninstall, data clear, network peer, microphone recording or voice-quality audition. Actual owner credential/content accessed only for local verification/private backup; never committed or logged.

Read-only deployed UI check opened Memory and verified both enabled edit controls, then closed without owner-data changes. Android debug 16 KB native alignment warning observed and dismissed with OK only; current phone uses 4096-byte pages. Final packaging must address alignment; no voice replacement or persistent warning-setting change. Evidence: docs/verification/backend_46. Private backup and rollback APK remain outside Git. Next phase 47 integrates useful phone-local tasks with the approved conversation path; final design and sync remain deferred.

## 2026-12-03 — Phase 47 phone task replies qualified

Baseline 4d4735a (Phase 46 pushed and remote matched). Found immediate note/reminder JSON lacked the msg_id expected by the approved native voice bridge. Added completed voice-only adapter using existing exact exchange persistence; retained task_status/errors and typed-command behavior. No model/native voice changes. Authorization refusals remain denied; history-write failure never re-executes a task or claims rollback.

36 backend/qualifier tests, 26 Android units and one physical Motorola embedded HTTP case passed. Separate loopback port 15047 kept the approved app running; verified synthetic note save/read, task validation error and natural reminder with exact pollable reply IDs. No real account, microphone, model or peer use. Test apps/log removed and approved APK unchanged. Evidence: docs/verification/backend_47. Not yet promoted to the daily app. Next phase 48 adds usable explicit spoken phrases before a combined controlled update; reminder notification delivery is separate from scheduling success.

## 2026-12-03 — Phase 48 spoken tasks installed, owner dictation pending

Baseline b668b97 (Phase 47 published and remote matched). Added explicit spoken note save/list/read, exact duplicate-safe per-account title lookup, explicit timezone setup and bounded relative minute/hour reminders. Preserved full note text and ordinary typed behavior. Relative schedules round upward at existing minute precision and derive DST fold from actual elapsed time. Long spoken task results explicitly identify a preview while full data/result remains available; failures stay failures. No native voice/model/seed changes.

76 tests passed; final disposable build 1m 58s and real Motorola embedded HTTP phrase qualification passed on separate port 15047. Six packaged Python modules matched source. Synthetic apps/log removed without stopping approved app. Same-identity combined update built in 2m 2s and installed only after a fresh verified private full backup. All 28 approved native libraries and manifest unchanged; private roots matched immediately after install, last 200 history entries/core matched after startup and voice bridge became ready. Owner private credential/data used only in memory/local verification/protected backup; no content/credential or private snapshot hashes published.

Evidence: docs/verification/backend_48; usage: docs/PHONE_TASKS.md. Read-only UI automation hit a hierarchy parse error; owner was then seen using another app, so avoid repeated foreground takeover/microphone activation. Owner Hold to talk note save/read acceptance question is pending. No live dictation, new speech-quality/latency or reminder notification delivery pass claimed. After acceptance, next Phase 49 integrates explicit native reminder delivery controls in the daily voice app. Approved voice stays fixed, final visual design and sync remain deferred.

## 2026-12-03 — Phase 48 owner dictation failure and repair underway

Owner reported note save/read misunderstood/failed. Read only the two recent test-specific inputs/matched replies: tiny.en heard garbled save syntax and title instead of titled; ordinary chat gave a misleading acknowledgement without performing the task. Preserve the conversation, do not treat it as note success. Source now accepts clear title/say variants and deterministically clarifies the observed ambiguous action without saving or entering model chat. Voice chat prompt also forbids unverified action claims; no universal model-compliance guarantee.

112 targeted tests passed, one optional laptop Ollama test skipped; real disposable Motorola HTTP qualification passed the exact observed failure regression. Compared unchanged ASR worker with five archived synthetic clips: tiny median 0.312s, base quantized 0.737s, small quantized 2.589s. Small correctly recognized all five; these sequential short clips are not live owner-accent or end-to-end proof. Selected official checksum-verified small.en-q5_1 recognition weights. All 28 native libraries and Sopro synthesis/reference/settings remain unchanged; only ASR manifest/weights change. Guarded updater validates that sole manifest exception and checksum-stages/atomically replaces the model after a full private backup. Transfer failure test proves no replacement on mismatch; public-word device transfer control passed/removed.

Standard APK build 2m 13s; daily candidate 1m 59s. Guarded promotion currently running; no installed-repair or new owner dictation pass yet. Evidence: docs/verification/backend_48_repair; details: docs/phases/PHASE_BACKEND_48_REPAIR.md. Phase 49 remains held until acceptance; final visual design, Wi-Fi and multi-device deferred.

## 2026-12-03 — Phase 48 real save/read accepted after punctuation repair

Intermediate Small update installed safely, but owner still reported failure. Confirmed recognizer was loaded; observed a numeric garbled save action and comma-containing read request. Owner explicitly consented to one private diagnostic recording. Compared the identical 6.46s recording locally across settings, with no audio upload. Current Small baseline recognized it correctly and the production app genuinely saved shopping/buy green tea: real voice_task ID, 4.416s release-to-speaker, task 0.031s. No further recognition/native/synthesis change selected. Host audio/detailed transcripts and temporary phone copies removed; sanitized metrics only retained.

Fixed field commas/colons and numeric garbled-action refusal. Final 114 tests passed, one optional laptop Ollama test skipped; real embedded Motorola exact failure/punctuation regressions passed. Final candidate built in 2m 19s and installed after a fresh verified private backup, preserving all 28 native/model-manifest bytes from the Small installation and all account data. Existing note retained; no duplicate save asked. Owner then confirmed read-back. Durable-history/task-ID verification proves actual note read (not normal chat), exact reply and phone playback: 5.361s release-to-speaker, ASR 3.277s, task 0.034s, zero underruns; transient microphone file absent.

Phase 48 repair verified. Source/records/evidence: docs/phases/PHASE_BACKEND_48_REPAIR.md and docs/verification/backend_48_repair. Next Phase 49 wires existing owner-enabled background reminder/companion notifications into the daily phone app. No more voice tuning, final visual design or sync work now.


## 2026-12-03 — Phase 49 standalone reminder wake and controlled deployment

Implemented a time-only authenticated next-wake projection and after-commit refresh; owner-controlled local-only mode of the existing service, immutable exact wake receiver, bounded delivery wake lock and review/pause/revision-cancel controls. Default off; no owner permission grants, voice/model changes, peer services or final design. Full current-session checks and existing receipt/claim/ack deduplication retained.

87 Python tests and 26 Android units passed. Real Motorola qualification on disposable port 15049 proved actual synthetic notification after ordinary process death, durable delivery receipt/state, cancellation, pause and session-change disarming; temporary apps removed and approved app untouched during qualification. Initial instrumentation teardown invalidated the setup, corrected using a guarded standalone debug host and requalified. Physical reboot/deep-idle behavior remains unverified.

Daily candidate 64b1c6ba0dbaa7bc3d37dfeea3f910b779c0e018edf73c8895bfb58f63e29135 passed identity/signature, exact 28-library and model-manifest preservation, packaged-source and normal-port checks. Initial updater stopped before installation when USB disconnected; owner reconnected. Guarded retry exited 0 after verified private backup and in-place install, unchanged private data before launch and matching account/history/core afterward. Voice bridge ready; no fresh microphone/audio audition.

Evidence: docs/verification/backend_49/{COMMANDS.md,tests_final.txt,android_unit_results.json,motorola_wake.json,candidate_preflight.json,promotion.json,secret_scan.json}. Phase: docs/phases/PHASE_BACKEND_49.md. Owner activation and screen-closed acceptance remain pending. Next owner step: Reminders → Enable, grant Android notification/exact-alarm access and return to Enable. Preserve approved voice; keep final visual design, desktop and peer work deferred. Reviewed checkpoint follows origin-only publication policy; no upstream activity.


Phase 49 UI addendum: automated read-only UI review could not obtain a hierarchy from uiautomator. No control, schedule or permission was changed. Functional owner permission/review acceptance remains pending; this is not a passed GUI check. See docs/verification/backend_49/read_only_ui.json.


## 2026-12-03 — Phase 49 owner activation confirmed

Owner enabled background reminders. Read-only ADB checks observed the enabled preference, allowed notification/exact-alarm app operations and running foreground reminder service. No assistant permission/schedule/voice change. Evidence: docs/verification/backend_49/owner_activation.json. Requested one owner-spoken two-minute drink-water reminder with Home/screen off afterward; actual delivery acceptance remains pending. Reboot/deep-idle still unverified.


## 2026-12-03 — Phase 49 owner delivery acceptance passed

Owner reported receiving the requested reminder after Home/screen-off instructions. Read-only phone-loopback GET /api/reminders uniquely identified the recent test reminder; delivered state and account-scoped durable native notification receipt were verified. Stored delivery timestamp equalled due time (0 seconds late at second precision). No reminder/permission/voice changes by assistant, no raw owner content or credentials saved. Evidence: docs/verification/backend_49/owner_delivery_acceptance.json. Phase 49 verified; physical reboot/deep-idle still unverified. Next assess useful existing reviewed phone-action/skill integration for standalone use, not more voice tuning or final design.


## 2026-12-03 — Phase 50 reviewed phone requests through voice

Implemented bounded exact saved-contact call/SMS preparation and pending-request speech through the existing completed-voice reply protocol. Full owner authority checked before contact reads; no spoken confirm/release/send or guessed phone numbers. SMS content/whitespace preserved; ambiguous names/message delimiters, missing contacts, revision races and storage failures refuse. Existing typed CLI and history-failure no-reexecution retained. Functional Phone requests entry opens the existing selected-contact and exact native review/cancel/handoff flows; no final design, new service/permission or automatic picker.

108 Python regressions and 26 Android units passed. Actual Motorola synthetic voice-route → exact review/cancel/intercepted ACTION_DIAL/ACTION_SENDTO/released-state/session-invalidation test passed on port 15050. No real contact, call/message, microphone or voice-model access during qualification; test apps removed and daily app not force-stopped during qualification. Initial new whitespace test caught and fixed structural delimiter overconsumption; failed synthetic logs remain outside Git.

First installer preflight refused while the phone was in use. Owner confirmed foreground availability; guarded retry exited 0 after verified private backup, in-place update, unchanged private data before launch and matching account/history/core afterward. All 28 native libraries and complete model manifest identical; voice bridge ready. Read-only reminder opt-in/service preservation passed, no new permissions/schedules. Installed APK SHA-256 baf6160cbe8f7694b6fb698a5afcd7857937ac2c782294ba0196f7e9f24df51e.

Phase record: docs/phases/PHASE_BACKEND_50.md. Canonical commands/evidence: docs/verification/backend_50/. Owner-selected contact and live preparation/review/cancel acceptance pending; no real call or text needed. Pause for that important manual selection rather than choosing a contact on the owner's behalf. Keep approved voice, standalone-phone priority and deferred final design/desktop/peer scope. Reviewed checkpoint follows origin-only publication policy; no upstream action.


## 2026-12-04 — Phase 50 owner-selected contact ready

Owner reported saving the selected entry. Read-only masked app lookup independently confirmed one exact match for the requested test alias. No OS address-book query, contact detail/credential logging, draft creation, permission or voice changes by assistant. Evidence: docs/verification/backend_50/owner_contact_readiness.json. Requested owner voice preparation, exact review and Cancel request; no dialer opening or communication needed. Acceptance still pending.


## 2026-12-04 — Phase 50 owner review/cancel acceptance passed

Owner confirmed the correct contact appeared after the requested voice preparation/review/cancel steps. Read-only app-level lookup/request-state verification confirmed the latest matching call request is cancelled and was not released to the dialer. No request mutation, OS address-book access or raw contact/credential logging by assistant. Evidence: docs/verification/backend_50/owner_review_acceptance.json. Phase 50 verified; no real call/SMS sent or live owner SMS test is claimed. Next Phase 51 assesses offline phone hands-free/wake readiness without recording or enabling continuous listening; approved voice and deferred final design/peer scope remain unchanged.


## 2026-12-04 — Phase 51 passive hands-free readiness assessment

Android disposable capability probe passed (one instrumentation test, build exit 0). Motorola reports API 37 with recognition/on-device services available and aggregate English installed/pending/supported offline-language flags. No microphone grant/capture/startListening, generic recognizer, model download, daily-app update or owner data access. Test apps removed and daily APK unchanged/not force-stopped. Evidence: docs/verification/backend_51/motorola_capability.json; commands/results/limits in docs/phases/PHASE_BACKEND_51.md.

Audited existing Phase 4.5 Vosk wake implementation and located the existing small English model and project Vosk dependency; no custom ONNX/TFLite wake model found under the existing model/training_runs directories. No ambient/user recordings accessed. Platform support is not wake, language-specific completeness, performance or battery proof. Keep accepted Small/Sopro unchanged; next Phase 52 uses existing wake grammar/model and synthetic phone audio before real capture/activation. No default-assistant/cloud/peer/final-design change.


## 2026-12-04 — Phase 52 synthetic offline phone wake component verified

Pinned official-demo Vosk/JNA dependencies are opt-in androidTest-only; target/production APK contains no wake libraries. Existing public small-English model/grammar and 13 generated PCM cases transferred with hash/parity checks. Nine existing host wake tests passed (37 deselected). Corrected test-only Java API/PSS types, rebuilt successfully, and actual Motorola instrumentation passed all cases, including confusers/quoted/long phrases/noise/silence/mixed stream. 56.072s audio decoded in 1.902s (RTF .03392), load 733ms, PSS delta127573KiB (~124.6MiB). No microphone grant/capture, real/ambient recordings, approved voice/model access or daily-app change. Test apps removed.

Evidence/commands: docs/phases/PHASE_BACKEND_52.md and docs/verification/backend_52/. APKs/generated audio/models/raw logs outside Git. No live wake/battery/screen-off inference from these numbers. Next Phase 53 explicitly enabled foreground-only wake/command/reply loop with reply/lifecycle/account/permission pause and approved voice bytes preserved; do not auto-enable microphone. Final design/peer scope remains deferred.

## 2026-12-04 — Phase 53 preliminary checks

`PYTHONPATH=. .venv/bin/python -m pytest tests/test_phone_update_preflight.py -q`: exit 0, 12 passed. Python compile and git diff whitespace checks passed. Android production-decoder instrumentation added; build and physical result pending. No live microphone/owner hands-free acceptance is claimed.

### Phase 53 guarded promotion refused before install

Owner confirmed foreground availability. Private backup transfer completed but the independent tar checksum differed; updater correctly raised before install and reopened the original app. Installed APK SHA was independently rechecked as the unchanged Phase 50 artifact. Private archive remains mode 0600 outside Git and is explicitly unverified. No daily wake activation or live microphone test occurred. Investigating transport/tar stability using only the unchanged public ASR weight; do not bypass backup checks or claim deployment.

## 2026-12-04 — Phase 53 guarded daily deployment passed; owner wake acceptance pending

One bounded fresh retry passed the unchanged full private backup checksum guard; no check was weakened. Initial mismatch cause was not established (immutable public-model direct/pipeline tar checks matched). In-place update exited 0: exact package/signer, all 28 existing native libraries and approved voice manifest preserved; only two explicitly reviewed supplemental wake natives/public assets added. Private data was identical immediately after install, and account/history/core matched after startup. Voice bridge ready. Read-only checks confirmed reminder opt-in/service preserved and no wake-model extraction before owner Enable. No uninstall, data clear, permission grant or assistant microphone activation. Candidate/installed SHA-256: `9ff79290e55c5cb580526d8ce81953d644e041c308d177c72e02de8027fe77ae`.

Evidence: `docs/verification/backend_53/promotion.json`, `post_update_defaults.json`, `motorola_runtime.json`, `candidate_preflight.json`, `reviewed_wake_additions.json`, `supplemental_library_provenance.json`. The first refused attempt is retained in `promotion_refusal.json`; unverified and verified private archives remain owner-only outside Git. Build, 26 JVM tests, 12 preflight tests, production-decoder synthetic cases and preservation checks passed. Owner-enabled real wake/reply test requested and pending. No all-day/screen-off, battery, barge-in or live wake accuracy claim.

## 2026-12-04 — Phase 53 live wake acceptance failed; matched local diagnosis

Owner reported no vibration despite repeated wake words, with ready status shown. Permission/model/haptic settings were present. One explicitly consented 7.5-second manual sample was replayed locally on the exact Motorola decoder: one repetition accepted, another rejected; no microphone opened by replay, test apps removed, daily APK unchanged. No raw audio/transcript in evidence. A narrow phonetic/cue/readiness repair is being qualified. Real wake acceptance remains failed/pending; do not advance to background wake.

### Phase 53 repair matched tests passed; diagnostic copies removed

Exact phone replay: baseline accepted one repetition; repaired production decoder accepted two after explicit appended silence. All 13 generated wake/confuser cases, command endpoint/silence, denied microphone guard and 26 JVM tests passed. Updater preflight: 12 passed. Consented host clip/local transcripts and owned phone diagnostic copies removed; a different daily transient capture was not deleted. No raw audio/transcript uploaded or committed. Daily repair candidate build is in progress; live owner acceptance remains pending.

## 2026-12-04 — Repair deployment incomplete; supplied classifier assessed

Guarded updater tool session ended without a completion receipt. Latest archive is unverified; independent phone check confirms the unchanged initial Phase 53 APK (9ff79290...) remains installed and the daily app is running. Repair candidate was not installed; exit cause was not observed. Do not bypass guards, infer success or repeat blind full backups. Owner then supplied an explicit hey_sora.onnx file. Schema inspection and pinned synthetic-only local smoke test passed; positive wake samples score .846/.888, near-phrase Hey sore .779 at provisional .5 threshold. These are classifier smoke results, not owner/phone acceptance. No user training recordings were accessed. Separate Android-test-only native pipeline parity assessment is in progress, preserving the daily app.

## 2026-12-04 — Supplied wake model phone pipeline verified

User supplied a valid 203929-byte custom classifier and reported previous own-voice success. Sidecar threshold 0.3 was read as configuration only; no training recordings/scripts executed. Pinned cached Android ORT 1.20 verified against official Maven checksum, test-only source/dependency. First native dependency-loading test failed before inference and cleaned up; explicit dependency load fixed it. Full synthetic phone pipeline and shared implementation matched host scores with maximum error 0.00000650. Shared run: 56.072s audio / 3.621s decode, load 60ms, extra PSS 27103KiB. No mic, owner audio or daily-app change. Preparing owner-controlled 90-second separate checker with Internet permission absent and no raw audio persistence; live acceptance pending.

## Owner phone wake acceptance — verified 2026-12-04

Fresh offline Sora Wake Check APK 95ec7018a5003cd5865d8245d35a335f76c12667127dc328cca9a390ef0d4b39 installed with no Internet permission and no microphone activation/grant by assistant. Owner manually opened/started it and reported all requested wake attempts detected. Native stopped-session summary: 6 detections, 427 frames (~34.16s), peak .862806, max frame RMS 569.425, original threshold .3, no runtime failure, no audio saved/sent. Asked about count discrepancy; owner explicitly confirmed saying the phrase more than three times. Do not claim exactly three triggers or a long-duration false-positive/battery test.

Verified exact owned test APK and same phone, read only bounded numeric summary, uninstalled the temporary checker, and reverified the approved daily APK unchanged. No raw audio/transcript collected or new training. Source/evidence includes the earlier Vosk repair whose guarded daily installation did not complete; do not accidentally treat that candidate as installed. Next integrate the owner-accepted custom model into the approved foreground conversation loop, preserving Small ASR/Sopro, memory/tasks and reviewed native/model assets. Strict guarded-update recovery remains required.

## 2026-12-04 — Phase 53C accepted classifier integration in progress

Phase 53B checkpoint 4e5a88c confirmed published. Added optional runtime classifier adapter using the exact owner-accepted model and .3 threshold, existing bounded capture/endpoint/unchanged voice bridge and per-turn latch/reset. Strengthened guarded shutdown through foreground check, normal native-worker lifecycle and exact-UID empty-process verification before backup. Raw backup/hash/data guards remain unchanged. Runtime Android build and 26 JVM tests passed; 19 updater tests passed. Native adapter qualification and daily deployment pending; original installed app remains unchanged.

### Phase 53C candidate qualified; phone availability required

Native adapter golden-threshold/latch/reset/invalidation/checksum tests and actual parent denied-microphone/endpoint tests passed on Motorola with synthetic data only; temporary apps removed, daily APK unchanged. 26 JVM and 20 updater tests passed. Strict candidate preflight passed all 30 existing native/voice/old-wake byte checks and same signer/identity; only reviewed ORT pair/custom assets added. Candidate 443f2556abf84ad0de9598de692ab8283dfcf69f0bd2e029562b071169f35bf9. Independent verified-AAR strip provenance recorded. Approved voice screen not foreground; owner availability requested before guarded deployment. No install or integrated live reply acceptance claimed.

## 2026-12-04 — Guarded Phase 53C deployment started

Owner confirmed phone availability. Existing voice Activity became ready; normal lifecycle shutdown and exact-UID process quiescence passed. Before-snapshot saved privately and full archive transfer started. No installation or backup verification claimed yet. Durable updater log: /mnt/data/Companion/recovery/backend_53C/promotion.log; expected public completion receipt: docs/verification/backend_53C/promotion.json. If interrupted, inspect the log, installed APK hash and active updater process before any retry; never start a second updater during archive transfer. Hands-free remains owner-enabled only.

## 2026-12-04 — Guarded custom wake deployment passed

Owner made phone available. New lifecycle/exact-UID quiescence completed; fresh owner-only backup verified and in-place installation exited 0. Installed APK SHA-256 443f2556abf84ad0de9598de692ab8283dfcf69f0bd2e029562b071169f35bf9 independently confirmed. All 30 prior native libraries, approved voice manifest and old wake assets preserved; reviewed custom ORT pair/model pack added. Private data byte-identical immediately after install and account/history/core snapshots matched after launch. Normal warmup restart completed and voice bridge ready. No uninstall/data clear/permission grant or assistant microphone activation. Earlier backup failure cause remains unproven; this quiescent attempt succeeded without weakening any checksum.

An initial post-check assumed background reminders remained enabled and failed. Comparison against the actual verified pre-update archive showed they were already paused; every reminder preference and active profile key is unchanged. Preserve that paused owner state and do not silently re-enable. New custom wake cache absent before owner Enable. Evidence: promotion.json, post_update_defaults.json, reminder_before_after.json. Owner full wake->question->same approved voice acceptance requested and pending.

## 2026-12-04 — Owner integrated wake/reply acceptance passed

Owner confirmed the updated Sora woke and replied after explicit Enable/wake cue/question. Approved speaking/ASR native and model bytes are unchanged by the verified update. Owner additionally asked for a song and clarified that Sora spoke instead of singing; the current runtime config selects streaming `sopro_tts` speech and contains no singing/music path. Record real singing as a separate future capability; do not replace/tune the accepted voice or claim melody generation.

Attempted optional transcript-free wake/cue event collection after confirmation, but the phone was disconnected before it could be read. No event counts inferred or stored, no reconnect requested for this optional check, and no raw speech/transcript collected. Owner physical confirmation plus prior actual phone component/adapter and strict installation evidence establish the scoped foreground milestone; no screen-off/background/battery claim. Reminder settings are preserved in their pre-existing paused state. Phase 53C is verified; next core milestone is explicitly owner-controlled background/screen-off voice, separately qualified.

## 2026-12-04 — Phase 54 background voice implementation and isolated tests

Baseline 984f1673788b56767b0f63bc7f2110df4c4b5a3e. Added an optional explicit 15-minute microphone foreground service, ephemeral owner admission, ongoing Stop notification, bounded CPU lock, account/permission/notification checks and non-sticky lifecycle. Activity-to-service transfer first closes the existing fixed-port native runtime; process-local ownership prevents overlapping workers and stale cleanup. Existing approved voice, utterance protocol and reminder preferences are unchanged.

Final standard build/Android test APK/JVM tasks exited 0 (31 JVM tests, zero failures/errors/skips). Actual Motorola fresh-package guard tests passed 2/2 without granting microphone permission or loading voice models; disposable packages removed. Updater preservation tests: 20 passed. Sources backed up externally under recovery/backend_54/before. Daily candidate build/review is in progress. No daily install, microphone activation, screen-off acceptance or battery claim yet. Keep final design and singing deferred.

## 2026-12-04 — Phase 54 qualified candidate, installation pending

The final call-interruption guard is included in the qualified standard and daily rebuilds (exit 0). 31 JVM tests and 2 fresh-package Motorola guard tests passed again; disposable apps removed. Strict default updater review passed for candidate 8cf50c4785760373c8860ab3961d53b88bdf2e6713010be7f9a0b91bfa555c01: all 32 existing natives, 20 old/custom wake assets and approved voice manifest preserved, same identity/signer, no replacement/addition exceptions. Source secret scan exited 0. Evidence: docs/verification/backend_54/. Approved voice Activity is not foreground; no daily installation, microphone grant, background activation or private-data mutation was attempted. Implementation is checkpoint-ready awaiting owner availability for guarded backup/update and explicit screen-off acceptance. All-day endurance remains unverified.

## 2026-12-04 — Phase 54 guarded deployment started

Owner confirmed foreground availability. Qualified candidate 8cf50c47 is ready for the existing strict updater without any native/model replacement allowance. Begin private verified backup, quiescence, in-place installation and unchanged account/history/core verification. Keep background listening off; no microphone grant or paused-reminder enablement. Durable updater log: /mnt/data/Companion/recovery/backend_54/promotion.log. Installation is not yet claimed. If interrupted, inspect this log and installed hash before retrying; never launch a second updater during backup/install.

## 2026-12-04 — Backup refusal diagnosed before installation

First transfer was refused because the fresh device tar checksum did not match the host archive; installed APK was independently confirmed unchanged at 443f2556. Two short quiescent device checks matched, while a longer streamed comparison showed source hashes changing during transfer. Owner confirmed reopening Sora after Home appeared. Clarified that the app must remain closed while copying. No verification was weakened, no backup deleted and no update installed. Keep the unverified archive separately; do not present it as a verified restore point. Proceed with one guarded retry while the owner leaves the phone untouched. Existing disk-space guard remains enforced. Evidence: backup_refusal_diagnosis.json, repeated_device_tar_diagnosis.json, transport_diagnosis.json.

## 2026-12-04 — Phase 54 guarded deployment verified, owner screen-off test pending

With Sora left closed during copying, the unchanged strict updater completed: verified owner-only private backup, lifecycle/UID quiescence, in-place install, byte-identical private data immediately afterward, matching account/history/core snapshots and normal local voice warmup. All 32 approved natives, old/custom wake assets and voice-model manifest preserved. Installed candidate SHA-256 8cf50c4785760373c8860ab3961d53b88bdf2e6713010be7f9a0b91bfa555c01 independently verified. Reminder preferences exactly match the verified archive and active profile is preserved; background voice service is not running. No assistant microphone grant/start, uninstall or data clear. Source checkpoint 78a95e2 is verified on origin/main; upstream untouched.

Evidence: promotion.json, post_update_defaults.json and publish_checkpoint.json under docs/verification/backend_54. Owner was asked to explicitly Start the 15-minute mode, wait for actual listening, lock screen, wake/question/reply, then use notification Stop. Result pending; do not infer real screen-off acceptance or all-day battery from synthetic guards. Host free space is about 0.6 GB after preserving both the unverified failed archive and fresh verified backup; no archives deleted. Avoid another large build/backup until space is addressed.

## 2026-12-04 — Phase 54 owner screen-off acceptance passed

Owner explicitly started the 15-minute background mode, locked the Motorola, woke Sora, heard the approved voice reply and used notification Stop; confirmed all three worked. Independent follow-up found no running BackgroundVoiceService. No diagnostic recording or raw transcripts collected. Optional whitelisted lifecycle logs yielded no retained events, so no event counts are inferred. Acceptance evidence: docs/verification/backend_54/owner_live_acceptance.json.

Phase 54 is verified for this bounded owner-controlled screen-off conversation/Stop flow. Retain the 15-minute limit and no-auto-restart policy; all-day battery, prolonged/OEM interruption recovery and singing remain unqualified. Source/deployment checkpoints are on origin/main; final acceptance records are ready for checkpoint. Host has about 0.6 GB free; identify the first failed/unverified archive for optional owner-approved cleanup while retaining every verified backup before another large build.

## 2026-12-04 — Owner-approved failed-copy cleanup

Owner approved deleting only the first failed/unverified Phase 54 archive. Rehashed the fresh verified archive against its successful receipt before deletion, then removed only the exact failed archive with SHA-256 8586f66c67cf6c5f200e8c1c37d2faf06dc44c5927d713c4d982dd57a51682df (1,935,554,048 bytes). Failed-attempt metadata and all nine verified archives remain; verified inventory unchanged. Btrfs free-space accounting settled afterward to about 2.4 GB free. Evidence: failed_archive_cleanup.json. No app/data/model or permission changes. Phase 54 remains verified; next core work is longer owner-controlled background use and interruption/battery qualification, retaining the accepted voice and monitoring backup capacity.

## 2026-12-04 — Phase 55 implementation started

Baseline afb3d3d. Added explicit 15/60-minute background choices, duration bound to the private pending owner admission (not an intent), monotonic expiry and bounded wake lock. Private last-session cache records only numeric counts, requested/elapsed time, sanitized stop reason and supported whole-device battery samples. A battery broadcast observer invalidates drain calculations after charging/unknown power; no all-day extrapolation. Approved voice/models, task protocol and paused reminders are unchanged. JVM/Android synthetic serialization and rejected-start guards are being built; no Phase 55 daily deployment or microphone activation yet. Source backups: recovery/backend_55/before.

## 2026-12-04 — Phase 55 automated and isolated-device checks passed

Standard build/Android test APK/JVM tasks exited 0: 35 JVM tests, zero failures/errors/skips. Existing updater suite: 20 passed. Actual Motorola fresh-package guard class: 3 passed, including synthetic report serialization with null/unknown battery fields, forged unissued duration rejection and exclusive runtime cleanup. No microphone grant, native voice/model startup, personal audio or daily-app mutation. Disposable packages removed. Source/standard artifact hashes recorded under docs/verification/backend_55. Daily candidate is building; strict preservation review, guarded deployment and owner extended-mode acceptance remain pending. A controlled-stop report is not current listening-state authority and may remain from an older run after an abrupt OS kill.

## 2026-12-04 — Phase 55 reviewed candidate ready

Candidate 0fa758cfd27efc8451949f74aee6aa4c0c00e59011be83930a82cd9803d8f855 passed the existing default identity/signer/version/native/model preflight without exceptions: all 32 approved native libraries, 20 old/custom wake assets and approved voice manifest byte-identical to installed 8cf50c47. Source secret scanner exited 0. Root-space precheck satisfies the existing 512 MiB safety margin; the updater must recheck after quiescence. Owner confirmed foreground availability and was told to leave the phone untouched, including when Home appears during copying. No Phase 55 install or microphone start has happened yet. Runtime/source/model preservation and long-duration qualification remain distinct.

## 2026-12-04 — Phase 55 guarded deployment started

Owner confirmed the phone is ready and will remain untouched, including the temporary Home screen. Begin strict default backup/update of candidate 0fa758cf over accepted 8cf50c47. No preservation exceptions, microphone grants/activation or reminder enablement. Require verified private archive, unchanged immediate bytes and account/history/core snapshots before normal warmup. Durable log: /mnt/data/Companion/recovery/backend_55/promotion.log. Installation is not yet claimed; inspect this log and installed hash before any retry after interruption.

## 2026-12-05 — Phase 55 guarded update verified; unplugged owner check pending

Strict updater completed with Sora left closed during copying: verified private backup, same-identity installation, unchanged immediate private bytes and account/history/core snapshots, then normal local voice warmup. Independently verified installed APK 0fa758cfd27efc8451949f74aee6aa4c0c00e59011be83930a82cd9803d8f855, preserved reminder preferences and active profile, and inactive background service before owner testing. No assistant microphone grant/start or reminder enablement. Source checkpoint 90dce6b208ee34a2071c6fe2965011f0e5658045 matches origin/main. All 32 native libraries and voice/wake assets unchanged.

The prior completed report is absent. The first metadata check incorrectly trusted adb exec-out's return code for a missing cat target; corrected it with a remote shell test -f before parsing, without touching app data. Owner was asked to unplug first, explicitly choose 60 minutes, run a few locked-screen conversations over about three minutes, Stop while still unplugged and reconnect. This tests new selection/turn/Stop/report behavior, not completion of a full hour or all-day battery. Evidence: promotion.json and post_update_defaults.json. Host free space is now about 0.64 GiB with ten verified backups retained; resolve future backup capacity before another large archive, and do not delete verified backups without authorization.

## 2026-12-05 — Phase 55 owner rejection and matched private diagnosis

Owner reports slow replies and missed questions despite wake vibration. Do not mark Phase 55 accepted. Existing counters: 60-minute selection, 266.217-second unplugged run, 12 wakes, seven replies, three no-speech responses. Numeric bridge outcomes prove all three were fixed energy-gate rejections before ASR. Last seven played records median release-to-speaker 7.289 s (max 13.367), ASR 2.485 s, chat 2.481 s, first PCM 1.955 s. Two other wakes are not automatically assumed to be valid unanswered questions.

Owner explicitly allowed one offline private diagnostic clip. Fresh marker-guarded Sora Speech Check lacked Internet permission and required owner Record/Android microphone access; daily app stayed unchanged. Same approved Small weights and 28 native library bytes were verified. Initial preparation preserved words but did not reproduce quiet rejection or speed ASR. A bounded recognition-context experiment using the same Whisper library/model preserved the requested words and reduced matched ASR median from 2.470 s to 1.761 s. Five public generated sentences showed no additional word errors (one existing error in each setting); short-window performance is promising, not a broad accuracy guarantee or end-to-end improvement claim. All raw/private clip files and ASR log deleted; both disposable packages uninstalled. No raw audio was copied to host or uploaded; only numeric/boolean evidence retained.

42 JVM tests passed including gain/trim/noise guards and authenticated prewarm cancellation. Background chat prewarm source fix is prepared but not deployed. No repair is installed: daily APK remains 0fa758cf. A concrete backup cleanup proposal retains three newest verified snapshots and would remove seven older payloads only after explicit approval; current root space cannot hold another verified archive. Keep all archives until approval. Repair source/artifacts: recovery/backend_55_repair; records: docs/phases/PHASE_BACKEND_55_REPAIR.md and docs/verification/backend_55_repair/.


## 2026-12-05 — Explicit one-time backup retention cleanup

Owner approved keeping the newest three verified snapshots and deleting only the seven older archive payloads listed in BACKUP_RETENTION_PLAN.md. All ten planned archives were rehashed before action. Removed exactly 12,672,667,648 bytes; the retained three archive payloads and all ten backup receipts/metadata remain. Two unrelated incomplete-attempt archives were outside this approval and remain untouched. No phone data changed and no automatic future cleanup was authorized. Receipt: docs/verification/backend_55_repair/backup_cleanup_receipt.json. Independent inventory confirms the exact seven absent and exact three present; disk space is sufficient to prepare the next guarded backup.


## 2026-12-05 — Phase 55 capture/prewarm repair qualification

Implemented bounded input-only gain/trim after wake, sustained-activity fallback when the lightweight endpoint decoder has no words, exact 10-second PCM cap, and explicit no-speech retry feedback. Main Whisper remains authoritative for words; noise guards remain. Added authenticated cancellable background chat prewarm before listening, and version-2 numeric reports separating capture-side rejection from bridge HTTP 422. The smaller recognition-context experiment is diagnostic only and is not in this daily candidate; all existing ASR/synthesis/model bytes remain protected.

Offline Gradle `:app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` with background/Vosk/custom wake properties: exit 0, 45 JVM tests, no failures/skips. `.venv/bin/python -m pytest tests/test_phone_update_preflight.py -q`: exit 0, 20 passed. Fresh marker-guarded Motorola instrumentation `BackgroundVoiceGuardInstrumentedTest` with `sora_disposable_background_voice=1`: 3 passed; microphone never granted/started; both disposable packages removed. Two harness setup attempts stopped before instrumentation (absent-package return code and missing fresh files directory), with no daily-app changes.

Built daily-capture-repair.apk with existing approved JNI. Strict updater `validate` passed unchanged signing/version, all 32 existing native libraries, voice manifest and wake assets. Candidate SHA256 `6c3462d4b94bd649faf80fca6cc15ffd7ac817eb361ae9d6e46ec15653f047bc`. Evidence: capture_jvm_results.json, capture_guard_results.txt, candidate_review.json under docs/verification/backend_55_repair. Live owner conversation reliability and end-to-end latency remain pending. Owner confirmed phone ready; guarded fresh-backup installation started, outcome must be checked in promotion.json before any success claim.


## 2026-12-06 — Guarded repair installed; owner asleep, live acceptance pending

First updater attempt refused before backup/install because the old runtime did not become ready. Confirmed the approved UID had only its Java process, performed one normal lifecycle quiesce/force-stop, then reran the unchanged updater. Retry verified a fresh complete private backup, installed in place, verified private bytes immediately after installation and preserved conversation/core snapshots, and restored normal voice readiness. Promotion receipt: docs/verification/backend_55_repair/promotion.json. No rollback, uninstall, data clear or weaker preservation rule.

Independent post-install check: SHA256 6c3462d4b94bd649faf80fca6cc15ffd7ac817eb361ae9d6e46ec15653f047bc; profile/auth fields preserved; reminder preference bytes identical and paused; background voice off. All 32 approved native libraries, ASR/speaking models and wake assets remain unchanged. Owner is sleeping and explicitly authorized continued work. Do not start microphone, retain another private clip or play test replies while they sleep. Live missed-question acceptance and end-to-end timing are pending, not inferred from JVM/guard tests or ASR microbenchmarks.

The original three retained verified restore points remain, plus the newly verified pre-repair backup. No further old-archive deletion was performed or authorized. Independent numeric evidence: independent_post_install.json; prior report hash and trace row count recorded for fresh owner testing later.


## 2026-12-06 — Generated-only recognition-window qualification in progress

Installed capture/prewarm repair checkpoint 0e29859a73387a3d96a40fa8ee12c0506bd9b511 was pushed and live origin/main matched. Owner is asleep and authorizes continued unattended work. Broaden the diagnostic-only smaller recognition window check to 28 generated English fixtures: ordinary questions, note/reminder commands, very short stop/cancel/no, explicit negations, longer sentences, two synthetic voices and four low-amplitude variants. Use an isolated fresh offline package with microphone permission absent, no speaker/chat/tasks, same approved recognition weights/library, alternating 512/256 order and numeric-only report. Generator: scripts/generate_public_asr_fixtures.py. Daily speaking voice/model/native bytes remain unchanged. Do not infer human-accent acceptance or promote a shorter window merely because synthetic medians improve; check per-case word errors/critical commands first.


## 2026-12-06 — Broader generated ASR result and separate candidate preparation

Generated-only Motorola run completed: 28 cases/56 measured calls, warmups excluded, alternating order. Median 512-floor ASR 2.711 s vs 256-floor 1.518 s (recognition only). Both settings have eight word errors over six cases, 22 exact cases; no per-case error regression. All nine selected stop/cancel/negation cases are exact. All four quiet prepared fixtures pass the unchanged energy gate, three using bounded gain. This is not error-free recognition, human-accent acceptance or end-to-end conversation timing. Seven backend completed-turn/warmup tests also passed.

First generated-only harness attempt refused a fixture checksum before model comparison; disposable packages were removed and daily APK stayed unchanged. Retry used individually checksum-verified ADB push/private copies of public synthetic fixtures and public weights, then removed the unique public staging directory and both disposable apps. No personal clip, microphone, speaker, task/chat operation or upload. Numeric reports: public_window_comparison.json, public_window_summary.json, public_window_cleanup.json; instrumentation: public_window_instrumentation.txt.

Prepare canonical bridge-compatible ASR source/build instructions and a separate 256-floor candidate, using existing Whisper 1.8.5 static libraries and unchanged Small model. Default source build remains 512; 256 requires explicit build argument. Qualification must also exercise the exact production-protocol worker before considering any updater allowance. The installed daily APK remains 6c3462d4; its native guard has not been relaxed and no faster recognition worker is installed.


## 2026-12-06 — Exact faster recognition worker qualified for guarded promotion

Exact production-protocol worker completed 28 generated fixtures with 22 exact cases and eight total word errors, identical per-case error counts to the diagnostic setting. Median ASR 1.485 s; this is not live send-to-speaker timing. Canonical source/build script reproduces the NDK-stripped packaged binary byte-for-byte. Unstripped-vs-packaged hash refusal was resolved by proving the standard NDK symbol-stripped binary exactly matches the APK; no hash guard was bypassed. One successful run's host report filename was wrong, so results were not claimed until a fresh generated-only run completed and was collected. Disposable apps/public staging removed; no recording or playback.

Prepared daily candidate 0f16f3c5aee9861e82b9f560a97d0572debc6a2a25b446a7bc20e3a9e8f5cd89 against installed 6c3462d4. Exact APK/native review changes only libvoice_asr.so; 31 other existing native libraries, every model-manifest byte and wake asset remain identical. Source default remains 512; explicit qualified build selects 256.

Added an explicit ASR-worker-only updater allowance bound to old/new APK hashes, old/new worker hashes and unchanged model manifest. Default guard still refuses replacement. No extra/removed/other changed natives, model changes, wake changes, signer/package mismatch or combined exception is accepted. Updated receipts report one changed worker and 31 unchanged libraries rather than claiming all natives identical. All 34 updater tests passed, preserving the original 20 tests; seven backend warmup/completed-turn tests also pass. Model/synthesis bytes are not changed.

Owner authorizes continued repair while asleep. Proceed only through a new verified private backup and guarded in-place installation; keep microphone/listening off, reminders paused, do not play audio. Live owner acceptance stays pending.


## 2026-12-06 — Faster recognition repair installed and independently preserved

Guarded promotion completed with a new verified full private backup and in-place install. Installed APK SHA256 `0f16f3c5aee9861e82b9f560a97d0572debc6a2a25b446a7bc20e3a9e8f5cd89`; previous capture/prewarm repair `6c3462d4b94bd649faf80fca6cc15ffd7ac817eb361ae9d6e46ec15653f047bc`. Exactly one reviewed ASR native worker changed, SHA256 `2a507ff2573cea4a81380bc8595fa458744a7a16d295e8dcd9ae63283d0e6560`; 31 other existing natives, full model manifest and wake assets identical. Source rebuild reproduces that binary. All 34 updater tests and seven backend warmup tests passed; capture qualification remains 45 JVM/three phone guard tests passed.

Promotion verified private bytes unchanged immediately after install and conversation/core snapshots preserved. Independent check verified installed hash, unchanged profile/auth fields and reminder bytes, reminders paused, background voice off and RECORD_AUDIO app-op not running. Personal trace still has 49 rows and prior session report hash is unchanged: no synthetic turns were added to owner history. Evidence: fast_asr_promotion.json, fast_asr_independent_post_install.json, fast_asr_apk_review.json and asr_worker_allowance.json.

Then closed only the approved foreground app normally and through the existing exact-UID controlled stop; no approved app/native processes remain. Sleep handoff evidence: sleep_handoff_state.json. No microphone, speaker, new private clip, real contact, outgoing message/call or background listening was used/enabled during unattended qualification. Disposable apps and generated public staging were removed. The three original retained verified snapshots and both new verified update backups remain; no further archive deletion.

Status: implemented awaiting owner live verification. Recognition-only matched median improved 2.711 → 1.518 s, exact production-worker median 1.485 s; both settings retain eight fixture word errors/22 exact cases. Do not claim error-free recognition, live conversation latency, full-hour endurance or all-day battery. Next necessary boundary is owner-enabled foreground/background wake-and-question acceptance, fresh v2 report/capture-vs-bridge counters and new turn timings; do not start listening while the owner sleeps. Approved Sopro speaking voice remains unchanged.


## 2026-12-06 — Phase 56 authorized continuation

Owner explicitly asks to continue phases sequentially while asleep. Start independent phone-local skill review controls over existing supported declarative skill backend, followed by controlled input execution in Phase 57. Keep Phase 55 real voice acceptance pending, final visual design deferred, microphone/speaker off and all test data synthetic. Baseline 2a64043; source backups: recovery/backend_56/before.


## 2026-12-06 — Phase 56 implementation and locked-phone boundary

Implemented immutable supported-skill review snapshots, account-bound native list/read/sample-preview/approval/select/disable methods, a private functional Skills Activity and entry in the existing phone task row. No execution endpoint is exposed by these controls. Added five JVM review-policy tests; full Android unit suite: 50 passed. Backend/qualification suite: 50 passed, including preflight refusal for existing/daily apps, occupied backend and locked foreground testing.

The first synthetic foreground test timed out at its first controls; disposable cleanup completed and installed daily APK stayed unchanged. Read-only window-policy evidence then confirmed keyguard showing=true, inputRestricted=true, INTERACTIVE_STATE_SLEEP. Do not unlock, bypass keyguard or keep retrying foreground UI while the owner sleeps. Added a pre-install locked-phone refusal and a separate explicit client-only qualifier with no Activity/microphone/speaker. Native UI verification remains pending an unlocked phone; client/API behavior can be physically qualified independently.

Phase 55 installed voice repair remains awaiting owner live acceptance. Phase 57 input execution preparation may proceed independently after client qualification; neither source completion nor backend tests waive manual UI/voice boundaries.


## 2026-12-06 — Phase 56 source/client checkpoint

Client-only real Motorola qualification passed with no Activity, microphone, speaker, real owner data or note execution. Verified synthetic preview leaves notes empty, exact approval, selected version/idempotent retry, explicit disable, stale revision rejection, digest mismatch rejection and ended-session refusal. Test packages removed; installed daily voice APK unchanged and not stopped. Native foreground UI remains unverified because the phone is locked/asleep; the default foreground qualifier now refuses that state before installation. No daily promotion of this UI was attempted.

Commands: cached Gradle `-PsoraLive2d=false :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` and final client-test compile, exit 0; 50 JVM tests passed. `PYTHONPATH=. .venv/bin/python -m pytest tests/test_phone_skills_qualification.py tests/test_skill_proposals.py tests/test_skill_chat.py tests/test_note_skill.py -q`: 50 passed. `PYTHONPATH=. .venv/bin/python -u scripts/qualify_phone_skills.py --client-only` with frozen skills-client APK/test, fixed SDK aapt, private recovery/backend_56/client_device_logs and docs/verification/backend_56/device_client.json: exit 0, one device method, eight client checks true.

Evidence: docs/verification/backend_56/{jvm_results.json,python_results.txt,device_client.json}. Backups/builds/raw logs stay in recovery/backend_56 outside Git. Review-only controls have no /run route or code download. Proceed to independent Phase 57 exact-input preview and persisted execution retry identity under the owner's explicit continuation authorization; preserve pending Phase 55 live acceptance and Phase 56 foreground UI verification. Final visual design remains deferred.


## 2026-12-06 — Phase 57 started after published Phase 56 checkpoint

Phase 56 source/client checkpoint 2b6ac34 was pushed and live origin/main matched. Proceed to exact-input preview and persistent execution identity, preserving native/voice acceptance gaps. Existing server note ledger provides idempotency; native input and UUID must persist before network execution. Synthetic-only, no foreground/microphone/speaker while phone is locked. Backups: recovery/backend_57/before.


## 2026-12-06 — Phase 57 execution implementation ready for restart qualification

Added local-owner POST skill preview-input for approved/enabled supported skills. It returns exact UTF-8 input SHA256, formatted output and declared note effect without writing notes or run receipts. Ten new preview tests plus existing skill/qualifier suites: 60 passed. Native SkillInvocation preserves exact Unicode/whitespace, enforces supported input bounds and a canonical UUID; SkillInvocationStore atomically saves one account-bound app-private retry record before execution, never silently overwrites another request, and stores only a bounded receipt. This is app-private storage, not an additional encryption claim. Existing server note ledger remains authoritative.

Native controls preview the actual input and formatted result before explicit run confirmation, retain the same pending request after failure/restart, and provide an explicit warned discard that does not claim to undo/cancel server work. Replayed owner-edited notes are not overwritten; deleted-note outcomes are distinguished from creation. Formatting-only skills omit the server note request_id. Account changes stop local input access; old-profile callbacks are suppressed. No automatic retry, skill download or model inference.

Initial Android build/unit checks passed (54 tests). Preparing screen-free two-process device qualification with a real synthetic saved note, simulated lost acknowledgement, interrupted AtomicFile write, restart, same-UUID retry, edit/deletion preservation and disabled/account refusal. All foreground UI acceptance remains pending while the phone sleeps; no daily promotion of the new controls.


## 2026-12-06 — Phase 57 source/execution checkpoint

54 JVM and 60 Python tests passed. Real Motorola execution qualification passed two distinct processes, with synthetic notes only and no Activity, microphone, speaker or daily APK/data change. It verified: input preview has no note effect; request persisted before execution; another pending request cannot overwrite it; actual PID change; interrupted AtomicFile write recovery; original UUID returns one note; owner edits preserved; completed receipt persists; disabled replay refused; deleted note not recreated; wrong-request discard refused; changed account blocks saved input. The lost acknowledgement was simulated after an actual successful server write, not a measured real network outage.

Commands: cached Gradle `-PsoraLive2d=false :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` and final instrumentation compile, exit 0. `PYTHONPATH=. .venv/bin/python -m pytest tests/test_skill_input_preview.py tests/test_phone_skills_qualification.py tests/test_skill_proposals.py tests/test_note_skill.py tests/test_skill_chat.py -q`: 60 passed. `scripts/qualify_phone_skills.py --execution-only` with frozen skills-execution APKs, fixed aapt and recovery/backend_57/device_logs: exit 0, report docs/verification/backend_57/device_execution.json. Temporary apps/logs removed; approved installed APK unchanged.

Source implementation is awaiting unlocked foreground UI acceptance and later combined daily promotion; do not label those passed. Phase 55 real voice acceptance remains pending. Proceed independently to Phase 58 supported template creation so the owner need not use API/terminal commands. No arbitrary skill/code installation or final visual redesign.


## 2026-12-06 — Phase 58 started

Phase 57 checkpoint c8fb4d4 was pushed and live origin/main matched. Add pending supported-template creation on phone with no coding/terminal commands. No autoapproval/execution or arbitrary code capabilities. Preserve pending foreground/voice acceptance, installed daily APK and sleeping keyguard. Backups: recovery/backend_58/before.


## 2026-12-06 — Phase 58 source/client checkpoint

Added a functional New checklist skill form for human name/optional heading and formatting-only or personal-note output with a required note title. A stable ID is retained per open form; only supported pending proposal fields are sent. Separate existing review/approval/run gates remain. The native HTTP client accepts creation 201 only at exact POST contact/skill submission endpoints, preserving existing refusal tests.

58 JVM tests, 60 Python tests and a real Motorola screen-free creation/text-run method passed. Verified pending-only creation, same-ID repeat without a new version, edited template as a new immutable version, pending execution refusal, explicit approval, zero-note text preview/execution, persisted text receipt, pending note-template creation without a note, and ended-account submission refusal. Disposable packages removed; installed daily voice app/data unchanged. No Activity, microphone, speaker, model inference or code download.

Commands: cached Gradle `-PsoraLive2d=false :app:testDebugUnitTest :app:assembleDebug :app:assembleDebugAndroidTest` exit 0; selected skill/preview/qualifier Python suite 60 passed; `scripts/qualify_phone_skills.py --creation-only` with frozen skills-creation APKs, fixed aapt and recovery/backend_58/device_logs exit 0. Evidence: docs/verification/backend_58/{jvm_results.json,python_results.txt,device_creation.json}.

Foreground form/confirmation usability and combined daily promotion remain pending an unlocked phone. Continue independent Phase 59 bounded spoken skill listing/pending preparation with no approval/run through voice. This is supported checklist configuration, not arbitrary autonomous self-modifying code. Final visual design and existing live voice acceptance remain deferred.


## 2026-12-06 — Phase 59 started

Phase 58 checkpoint 392b394 was pushed and live origin/main matched. Connect only bounded spoken skill listing and pending checklist preparation, preserving explicit approval/run controls. No voice synthesis/recording test or daily-app change; use synthetic completed HTTP turns. Backups: recovery/backend_59/before.


## 2026-12-06 — Phase 59 verified checkpoint

Baseline 392b394: 108 Python tests and 58 JVM tests passed; actual Motorola synthetic completed-voice HTTP preparation/list/refusal/deduplication/history checks passed without audio. Owner then unlocked the phone; combined foreground review/create/preview/cancel/run/receipt-reopen test exited 0. Temporary apps removed and daily app unchanged. Standard app/test compiled, and the daily candidate built offline (4m31s) and passed default strict validation with 32 unchanged native libraries and all model/wake assets preserved, no replacement exception. No owner-data/microphone/speaker use during qualification. Secret scan clean; no deletions. Evidence: docs/verification/backend_59/. Live voice acceptance stays pending. Next Phase 60 guarded daily promotion with fresh private backup.


## 2026-12-06 — Phase 60 started

Phase 59 source/backend/combined UI checkpoint 50a4212 published and origin matched. Proceed with the qualified frozen daily APK and strict guarded private-backup updater. No voice-model changes or automatic listening.


## 2026-12-06 — Phase 60 guarded deployment verified

Promoted qualified daily APK 72a2a4e0ac66817d205a585613c84ef8e3ba45479984b86887167543bac3e0e5 over installed 0f16f3c5 using scripts/promote_phone_debug_update.py with the frozen Phase 59 candidate, Phase 55 previous APK, SDK 36 aapt/apksigner and owner-only private-backup parent; exit 0. Full fresh backup checksum and immediate post-install private-data equality passed. All 32 native libraries and voice/ASR/wake/model assets unchanged; same identity/signer, no uninstall/data clear. History/core-memory snapshots match and local voice bridge ready. Independent read-only check confirms installed digest, profile/authentication equality, byte-identical reminder preferences, reminders disabled, no running background voice service or microphone app-op. The first independent assertion incorrectly required a literal enabled=false preference; inspection proved bytes identical and enabled absent on both sides, whose PhoneReminderAlarms default is false. Corrected the audit to reflect that existing default, without changing any app preference.

Evidence: docs/verification/backend_60/{daily_update.json,independent_post_install.json}. Private backup, audit helper and raw logs remain outside Git under the private backup parent/recovery/backend_60. Phase 59 combined foreground UI passed before deployment; actual user speech, latency and voice acceptance remain pending the two requested owner turns. No unattended microphone activation or backup deletion.


## 2026-12-06 — Owner acceptance and Phase 61 started

Owner confirms both Hold-to-talk "Show my skills" and "What should we do tomorrow?" replied clearly and promptly after the guarded update. Record actual acceptance without claiming quantified latency/all-day reliability. Phase 60 published as b3f4819. Proceed with useful spoken reminder listing/read/cancel-by-title and duplicate-title/transaction safeguards; synthetic tests only.


## 2026-12-06 — Phase 61 final deployment verified

Final Python suite: 105 passed, exit 0, across spoken_reminders, reminders, reminders_api, android_reminder_delivery, phone_voice_task_qualification, spoken_tasks, voice_task_commands and spoken_skills. All older assertions retained. A newly added roundtrip regression reproduced a saved-title terminal punctuation mismatch; final lookup folds terminal ASCII sentence punctuation on both stored/request titles for comparison only, never rewrites stored text, rejects punctuation-only lookup and refuses every folded-title collision. The strengthened real Motorola synthetic qualification passed on port 15047, including saved-title punctuation, duplicate cancellation refusal, idempotent repeat and exact history replies; temporary apps removed and owner data/audio/models unused by qualification.

Offline standard app/test build exit 0 (3m); final daily build exit 0 (4m7s). Final daily APK ce992ab209a5bcb4e89e0ab05ae24730bbf8535fc9ed612376ab188820db4fcb passed default strict validation against the earlier a6ae1f3f deployment: all 32 native libraries, voice/ASR/wake assets and model manifests identical, same package/signer, no exception. The earlier a6ae1f3f guarded deployment also preserved data, but remains superseded because the additional punctuation regression was found before acceptance. Both restore points and receipts were retained.

Final guarded updater exit 0 with a fresh checksum-verified complete private backup, immediate private-data equality and account/history/core-memory snapshot equality after install. Separate read-only audit confirms installed digest, preserved profile/authentication and byte-identical reminder preferences, reminders paused, no running background voice service or microphone app-op. No automatic listening, owner reminder cancellation, backup deletion or final UI redesign. Evidence: docs/verification/backend_61/punctuation_repair/. Root backend_61 receipts describe the superseded first candidate, not the final install. Private archives/artifacts/logs stay outside Git under the existing backup parent and recovery/backend_61.

Owner Phase 60 real skill-list/conversation acceptance is preserved as clear/prompt. Phase 61 actual speech save/read/cancel check has been requested and remains pending; do not substitute synthetic text qualification for human ASR acceptance. Current handoff: docs/HANDOFF_PHONE.md.


## 2026-12-06 — Phase 62 priority correction

Owner explicitly prioritizes genuine coding/self-improvement over additional small fixes and checklist templates. Start actual phone-local generated-code/test/repair/version/rollback pipeline at 79ae162. Prior reminder live check deferred by owner steering; do not block this work on it or mark it accepted. Approved voice remains frozen.


## 2026-12-06 — Phase 62 implemented source checkpoint; real phone verification pending

At 79ae162, owner redirected work to genuine coding/self-improvement. Implemented real executable task-module generation, host-controlled tests and bounded automatic repair, retained regressions, immutable code/digests/source diffs, revisioned activation and previous-active rollback. Added the separate-process Android JS executor and on-demand local coding model process using existing approved weights, authenticated random loopback identity and no proxy/redirect transport. Added owner API/agent tools and background natural typed/voice learning/progress/use/improve/rollback, pending-request deduplication, authority checks and explicit interrupted-job state. No ordinary voice model/library/settings change or final UI design.

Verification: final selected Python suite 94 passed (exit 0); complete Android debug app/test build exit 0 in 1m7s after resolving the stable AndroidX dependency/minimum SDK and initial cold DEX timeout. Public cached text weights match the approved manifest. Host generator/execution adapters are test doubles. Actual phone qualification did NOT run: ADB disconnected during read-only package preflight, before any install/transfer. No daily app, microphone, speaker or owner data was modified by this phase. Source status is implemented awaiting device verification, not complete/deployed. Evidence/limitations: docs/verification/backend_62/STATUS.json; exact resume command: docs/phases/PHASE_BACKEND_62.md. Raw artifacts/backups/logs remain in recovery/backend_62 outside Git.

Phone reconnection is the important remaining dependency. Qualify actual generation/repair/isolation/rollback/natural task flow/restart before any guarded daily promotion. Earlier reminder live check is deferred by owner steering. Full core/native app self-rewriting, imported-skill acquisition and automatic routing of every unknown task are not claimed implemented.

## 2026-12-07 — Phase 62 disposable phone verification

The final Motorola qualification completed successfully. Real on-device Qwen generation produced a sum function; a deliberately faulty candidate was repaired; prior regressions were retained; a failed improvement left working code active; rollback restored the previously active version; a natural reverse-string request was planned, queued, deduplicated, generated and executed; isolated JavaScript state and timeout recovery passed; and the active module survived a force-stop/process restart. Cleanup removed only the disposable coding packages and staged model. No daily app was present after the ROM change, so no daily installation occurred. Evidence: docs/verification/backend_62/device_coding.json; 96 selected host tests passed; no microphone or speaker was used.

## 2026-12-07 — Phase 63 verification

Focused suite: 58 passed (`test_self_improvement.py`, code engine/jobs, spoken tasks, and voice task commands). Explicit owner authorization is required; ordinary inability text is rejected. Core/device/native/GitHub-install requests are staged and inactive. No phone deployment was performed in this host-only slice.

## 2026-12-07 — Phase 64 verification

Focused suite: 57 passed across GitHub import, skill proposals/agent/drafting, and self-improvement. Traversal, non-JSON/non-declarative manifests, size limits, owner authentication, pending-only persistence, and no-execution behavior were verified. External GitHub access was mocked; no repository content was imported during testing.

## 2026-12-07 — Phase 65 verification

Focused suite: 38 passed. Valid, malformed, missing, and mismatched SHA-256 pins were tested; digest verification occurs before persistence, and imported skills remain pending with execution and approval unchanged.

## 2026-12-07 — Phase 66 verification

Focused suite: 40 passed. Valid trusted signatures, invalid signatures, untrusted keys, malformed encodings, and unsigned digest-only compatibility were verified. No external repository was imported during testing.

## 2026-12-07 — Phase 67 verification

Focused suite: 40 passed. Source provenance persistence and proposal read/list exposure were verified without changing approval or execution behavior.

## 2026-12-07 — Phase 68 verification

Focused suite: 41 passed. The review bundle exposes provenance and safe actions while preserving read-only behavior; no approval or execution is possible through the review route.

## 2026-12-07 — Phase 69 verification

Read-only ADB checks passed. Candidate identity and native-library preservation were checked. Guarded promotion rejected the candidate before backup/install due to missing approved foreground-wake assets; no phone mutation occurred.
## 2026-12-07 — Phase 70 verification

- Focused provider tests: 4/4 passed (`tests/test_phone_local_provider.py`).
- Android build: `:app:assembleDebug` succeeded offline; package `com.miru.companion.phoneprobe`, versionCode 7/versionName 1.3.0.
- APK SHA-256: `94958ccda220247d89a17319d5c8d8c4a425fcb7f51d05e7feb6f424b5d5bd1a`.
- Native/wake asset checks: arm64 voice libraries, Vosk, ONNX Runtime, and `custom-wake` assets are present.
- Phone installation, qwen.gguf import, and live Chat/Memory verification remain pending; no phone state was changed.
## 2026-12-07 — Phase 71 verification status

- Diagnosis: phone model file present; local model process absent after restart; saved endpoint stale.
- Fix: Android runtime startup now restores the local Qwen process and Chat/Memory binding when `qwen.gguf` exists.
- Phone installation and cold-restart reply verification remain pending.
## 2026-12-07 — Phase 71 build and voice pack

- Phoneprobe build: succeeded as `com.miru.companion.phoneprobe` v1.3.0; SHA-256 `e483c85ff970c31788553d78a10585d8117ea33f563b385a65b6d795640ffafc`.
- APK inventory: 32 native libraries, Vosk, ONNX Runtime, foreground Vosk model, and `custom-wake/models/hey_sora.onnx` present.
- Voice pack: all ten entries extracted from the verified backup and checked against the app manifest; ZIP SHA-256 `f7ffe07442644e31f0e36ec8c5df9ead8d419ea3861b7c415736e42e46062d7f`; copied to phone Downloads.
- Device acceptance: archive import and guarded APK installation pending; no app update was installed in this turn.
