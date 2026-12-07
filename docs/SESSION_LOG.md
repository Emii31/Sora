# Session Log

## 2026-11-07 (Phase 2A Completed)
- Repaired `scripts/dev_local_smoke.py` to use a foreground Flask execution lifecycle with proper error propagation and `finally` cleanup.
- Created `docs/TRANSLATION_INVENTORY.md` to map UI translation scope and progress.
- Translated and rebranded the initial welcome/login interface (`templates/login.html`) to English and Sora branding.
- Verified `/api/health`, `/app`, and `/login` via isolated smoke test runs. Saved command evidence under `docs/verification/phase_02A/`.
- Updated project documentation (`docs/phases/PHASE_02A.md`, `docs/TRANSLATION_INVENTORY.md`, `docs/STATUS.md`, `docs/SESSION_LOG.md`, `docs/VERIFICATION.md`, `docs/DECISIONS.md`).

## 2026-11-07 (Phase 2B Emergency Recovery Incident)
- **Incident**: Phase 2B edit erroneously truncated `templates/index.html` from 12,807 lines down to 2,421 lines, discarding major application views and logic.
- **Recovery Action**:
  - Established isolated backup at `/mnt/data/Companion/recovery/20261107_emergency_recovery/` with full manifest and file hashes.
  - Rolled back `templates/index.html` to exact commit HEAD (`cbea20b436a255e3cd26d952aaf952c003990b65`). Verified byte identity (`git hash-object` matches `31c36dc06f55e58912215c28bd58514ed036b93c`, 12,807 lines).
  - Preserved valid Phase 2A login translation and Phase 2B login-copy corrections in `templates/login.html`.
  - Added strict editing guardrails to `CLAUDE.md` to prevent whole-file replacements, stubs, and unverified large deletions.
  - Corrected project status documents to reflect Phase 2B rollback.
- **Session History Source Note**: Prior session logs and context snapshots from early sessions are reconstructed from conversation archives and git history; any claims regarding intermediate uncommitted states during Phase 2B are explicitly qualified as post-incident recovery records.

## 2026-11-07 (Sora Git Publishing Policy & Checkpoint Push)
- Enforced Sora-only Git publishing policy: `origin` points to `https://github.com/Emii31/Sora.git`, `upstream` points to `https://github.com/kiyotakali/Miru.git` with push disabled.
- Recorded publishing policy in `CLAUDE.md` and `docs/DECISIONS.md`.
- Created policy checkpoint commit and pushed to `origin/main`.

## 2026-11-08 (Phase 2B.2: Identity Settings Panel Translation)
- Translated frontend-owned UI strings in Identity settings panel (field labels, placeholders, save button, flash messages, last-updated timestamp).
- Translated `settingsSaveIdentity` error and success messages ("Failed to save identity settings", "Identity settings saved").
- Changes: 12 insertions, 12 deletions (net 0), 12807 lines preserved.
- Preservation checks: Style blocks and Script blocks byte-for-byte identical (except for authorized UI string updates), DOM IDs, handlers, resources preserved.
- Verification: Syntax validated, git diff --check PASSED.
- Documentation created/updated (`docs/phases/PHASE_02B_2.md`, `docs/STATUS.md`, `docs/VERIFICATION.md`, `docs/SESSION_LOG.md`).
- Pre-edit backup saved at `/mnt/data/Companion/recovery/20261107_emergency_recovery/index_before_phase_2B_2_patch.html`.

## 2026-11-08 (Phase 2B.3: AI Models Settings Panel Translation)
- Translated frontend-owned UI strings in AI Models settings panel (headings, descriptions, field labels, placeholders, configuration status, loading/saving/testing feedback, success/error messages).
- Changes: Contextual patches in `templates/index.html`. 12807 lines preserved.
- Preservation checks: Style and Script blocks byte-identical (except authorized UI string updates).
- Verification: `git diff --check` PASSED.
- Documentation created/updated (`docs/phases/PHASE_02B_3.md`, `docs/STATUS.md`, `docs/VERIFICATION.md`, `docs/SESSION_LOG.md`).
- Pre-edit backup saved at `/mnt/data/Companion/recovery/20261107_emergency_recovery/index_before_phase_2B_3_patch.html`.

## 2026-11-08 (Correction: Phase 2B.3 Records)
- Correction: Appended missing Phase 2B.2 session history accidentally overwritten.
- Updated AI model descriptions to use Sora branding.
- Restored unintentional string changes in `settingsRenderAiriPanel`.

## 2026-11-08 (Test Coverage Recovery Incident)
- **Incident**: Independent review of commit `a3e6503` revealed that `tests/test_owner_ai_config_frontend.py` had missing test functions and assertions covering system invitation codes, account switching, and Windows platform copy.
- **Recovery Action**:
  - Restored all 9 original test functions in `tests/test_owner_ai_config_frontend.py` from commit `c1f8c67`.
  - Updated translated assertion copy expectations to English.
  - Added CLAUDE.md guardrail requiring translation changes to preserve existing test functions and behavioral assertions.
  - Verified full test suite (`tests/test_owner_ai_config_frontend.py`, `tests/test_owner_ai_config.py`, `tests/test_self_profile.py` — 18/18 passed). Saved evidence under `docs/verification/phase_02B_3/test_results.txt`.

## 2026-11-08 (Phase 2B.4: Devices Settings Panel Translation)
- Translated frontend-owned UI strings in Devices settings panel (connection headings, disconnect, connected devices list, online/offline labels, deletion confirmation).
- Changes: Contextual patches in `templates/index.html`. 12807 lines preserved.
- Preservation checks: Style and Script blocks byte-identical (except authorized UI string updates).
- Verification: `git diff --check` PASSED.
- Documentation created/updated (`docs/phases/PHASE_02B_4.md`, `docs/STATUS.md`, `docs/VERIFICATION.md`, `docs/SESSION_LOG.md`).
- Pre-edit backup saved at `/mnt/data/Companion/recovery/20261108_device_backup/index_before_phase_2B_4_patch.html`.

## 2026-11-08 (Phase 2B.5: System Account and Desktop-Preference UI Translation and Repair)
- Translate frontend-owned UI strings in the System panel: invitation code label, loading/copy feedback, local-mode hints, desktop pet shortcuts, screenshot stats notes, account heading, data retention explanation, switch-account confirmation, save button feedback.
- Repaired test assertion in `tests/test_owner_ai_config_frontend.py` to restore strict testing specificity.
- Restored VERIFICATION.md and SESSION_LOG.md history prefix completeness.
- Saved repair evidence under `docs/verification/phase_02B_5_repair/`.

## 2026-11-09 (Phase 2B.5: Final Translation and History Preservation)
- Translated remaining authorized UI strings in System panel: hotkey recording feedback, reset button, save-button feedback, and Miru-to-Sora branding in account descriptions.
- Implemented `scripts/check_history_append_only.py` to enforce documentation prefix integrity for `docs/SESSION_LOG.md` and `docs/VERIFICATION.md`.
- Verified all frontend tests, syntax, and structural constraints.


## 2026-11-09 (Phase 2B.6: Screen Observation and Wallpaper Settings Translation)
- Translated frontend-owned UI strings for screen observation (label, enabled/disabled states, auto-screenshot interval, analyzed screenshots header/loading text) and Android Live2D wallpaper (labels, buttons, status feedback).
- Updated Android capture UI components (_toggleAndroidScreenCapture, _updateAndroidCaptureUI, _updateAndroidWallpaperUI, _syncAllScreenCaptureUI, _updateCaptureHeaderIcon) to English and Sora branding.
- Enforced executable history prefix check via scripts/check_history_append_only.py with starting checkpoint baseline.
- Verified test suite (48 passed across frontend, user-settings, and mobile suites).
- Documentation created/updated (docs/phases/PHASE_02B_6.md, docs/STATUS.md, docs/TRANSLATION_INVENTORY.md, docs/VERIFICATION.md, docs/SESSION_LOG.md).

## 2026-11-09 (Phase 2B.7: Characters List and Detail-Display Translation)
- Translated frontend-owned UI strings in Characters settings panel:
  - Character list heading ("Character List"), upload button label ("Upload Model (.zip)"), loading state ("Loading..."), empty state ("No models found. Add one by uploading or searching in chat."), error state ("Failed to load character list: ").
  - Character-card badge ("In Use").
  - Detail panel navigation ("← Back"), loading state ("Loading character data..."), error state ("Failed to load: ", "Back").
  - Detail panel preview actions ("Use this character", "Change avatar") and Live2D layout controls ("Live2D layout", "Scale", "Save layout").
  - Detail panel form fields and hints (Character Name, Addressing User, Personality, Speech Patterns, Appearance, Backstory, Interests).
  - Character style settings heading and prompt hints (Role Summary, Role Summary (Detailed), Tone Style, Chat Tone, Character Archetype).
  - Advanced settings section and Memory Bank Name field.
  - Detail panel actions ("Save Character Settings", "Delete Character").
- Deferred action behavior, action dialogs (delete confirmation modal), and action handlers/save flash messages as authorized.
- Exact line count of `templates/index.html` preserved at 12807 (32 additions, 32 deletions).
- Ran syntax validation and regression test suite (68 passed).
- Enforced history prefix integrity via `scripts/check_history_append_only.py`.
- Documentation created/updated (`docs/phases/PHASE_02B_7.md`, `docs/STATUS.md`, `docs/TRANSLATION_INVENTORY.md`, `docs/VERIFICATION.md`, `docs/SESSION_LOG.md`).

## 2026-11-09 (Phase 2B.8: Character Action Dialogs and Feedback Translation)
- Translated frontend-owned UI strings for character action dialogs, saving/loading feedback, and action messages within the Characters settings panel:
  - Deletion confirmation modal ("Delete Character", "Delete this character model? Associated soul.md and avatar files will also be deleted. This action cannot be undone.", "Cancel", "Delete").
  - Feedback messages: "Saving...", "Character settings saved", "Save failed...", "Layout saved", "Uploading avatar...", "Avatar updated", "Upload failed...", "soul.md saved", "Renamed", "Rename failed...", "Character switched", "Switch failed...", "Character deleted", "Delete failed...", "Uploading...", "Model uploaded...", "Upload failed...", "Editor content not found".
  - Soul-editor feedback: "Loading...", "Failed to load...".
  - Rename dialog buttons: "OK", "Cancel".
  - Validation messages: "Name cannot be empty".
- Exact line count of `templates/index.html` preserved at 12807 (44 additions, 44 deletions).
- Ran syntax validation and regression test suite (68 passed).
- Enforced history prefix integrity via `scripts/check_history_append_only.py`.
- Documentation created/updated (`docs/phases/PHASE_02B_8.md`, `docs/STATUS.md`, `docs/TRANSLATION_INVENTORY.md`, `docs/VERIFICATION.md`, `docs/SESSION_LOG.md`).

## 2026-11-09 (Phase 2B.9: Chat Controls and Frontend Feedback Translation)
- Translated frontend-owned UI strings for chat controls and feedback mechanisms:
  - Chat composer: placeholder ("Chat with Sora..."), send button ("Send"), voice-input button ("Voice Input").
  - Companion panel: header ("Companion Panel"), description ("Shares chat history with the current ContextLife session"), controls ("Refresh", "Collapse").
  - Feedback: new-message indicator ("New Messages").
- Exact line count of `templates/index.html` preserved at 12807.
- Ran syntax validation and regression test suite (68 passed).
- Enforced history prefix integrity via `scripts/check_history_append_only.py`.
- Documentation created/updated (`docs/phases/PHASE_02B_9.md`, `docs/STATUS.md`, `docs/TRANSLATION_INVENTORY.md`, `docs/VERIFICATION.md`, `docs/SESSION_LOG.md`).

## 2026-11-10 (Phase 2B.9: First-Run Deployment Regression Fix and Test Specificity)
- Repaired first-run deployment regression by restoring the original `miru/server:0.2.0` image identifier in both the `selfImage` input default and the JavaScript fallback in `templates/login.html`.
- Updated `tests/test_first_run_wizard.py` to explicitly verify both image defaults (`miru/server:0.2.0`), restore the scoped `<h1>API Key</h1>` assertion, and restore checks for opening the selected port and checking previous deployment tasks.
- Ran first-run wizard and chat-error tests (`tests/test_first_run_wizard.py` and `tests/test_chat_error_copy.py`) via `PYTHONPATH=. .venv/bin/python -m pytest`, with 7/7 tests passed. Saved evidence under `docs/verification/phase_02B_9_deploy_fix/test_results.txt`.
- Enforced history prefix integrity via `scripts/check_history_append_only.py e40d2dbe88f00d794397d2186c7353995148789b` (PASSED).

## 2026-11-10 (Phase 2B.10: Onboarding Questionnaire Translation)
- Aligned `selfHostHome` defaults in `templates/login.html` and tested image/directory defaults.
- Translated the in-app onboarding questionnaire overlay in `templates/index.html` (welcome heading, subtitle, skip/next/finish buttons, 5 questions, text placeholders, option labels including student, casual, night_owl).
- Preserved all onboarding keys, option values, selection logic, async submission, and persistence behavior.
- Ran onboarding and wizard test suite (20/20 passed). Evidence saved under `docs/verification/phase_02B_10/test_results.txt`.
- Enforced history prefix integrity via `scripts/check_history_append_only.py` (PASSED).

## 2026-11-10 (Phase 2B.11: Memory Browser Overview Translation)
- Translated frontend-owned UI strings in the Memory browser overview (`templates/index.html`):
  - Domain tab labels: Projects, People, Topics, Self (`_DOMAIN_LABELS`).
  - Loading and error states in `navMemoryBrowser`: `"Loading memories..."`, `"Load failed: ..."`.
  - Empty state message in `_buildSlotGroupHtml`: `"No [Domain] memories yet. Chat more with [Miru], and they will organize them automatically."` (preserving character name and neutral pronouns).
  - Archived collapsible heading: `"Archived (n)"`.
  - Slot card metadata and status badge tooltips in `_renderSlotCardHtml`: `"Last active: YYYY-MM-DD"`, `title="Pinned"`, `title="Paused"`, `title="Archived"`, `title="Active"`.
  - Quick-entry index cards in `buildMemoryBrowserHtml`: Core Portrait, Journal (`[Name]'s Journal`), DDLs & Commitments.
- Preserved 12,807-line template, domain keys, item counts, icons, archive visibility rules, caching, routes, and all user data / stored memory content.
- Created `tests/test_memory_browser_dom.js` and `tests/test_memory_browser_dom_render.py`, and ran memory UI test suite (13/13 passed). Evidence saved under `docs/verification/phase_02B_11/test_results.txt` and `EVIDENCE.md`.
- Enforced history prefix integrity via `scripts/check_history_append_only.py 5067d9db4f3d5beb7b8d7785968c133e9461d5f9` (PASSED).

## 2026-11-10 (Phase 2B.12: Memory Detail View and Action Dialogs Translation)
- Translated frontend-owned UI strings in the Memory detail view and action handlers/dialogs (`templates/index.html`):
  - Detail view loading/error states (`"Loading..."`, `"Load failed: ..."`, `"Memory does not exist"`).
  - Status labels (`"Active"`, `"Paused"`, `"Archived"`), metadata fields (`"Summary:"`, `"Aliases:"`, `"Created:"`, `"Last active:"`, `"Related DDL"`, `"Content"`, `"Content is empty"`), and delete action button (`🗑 Delete`).
  - Slot action dialogs and feedback messages:
    - Archive confirmation & error (`"Archive this memory? It will not appear in the main memory view."`, `"Archive failed (...)"`).
    - Unarchive and pin error messages (`"Unarchive failed (...)"`, `"Pin operation failed (...)"`).
    - Delete confirmation & error (`"Are you sure you want to delete this memory? This action cannot be undone, and the main file will also be deleted."`, `"Delete failed (...)"`, `"Server rejected"`).
    - Edit modal (`"Edit memory"`, Title, Icon, Summary, Aliases, Cancel, Save, Save failed).
    - Merge modal (`"Merge into which memory?"`, merge description, candidate check `"No other memories available to merge in this domain"`, Confirm Merge, progress indicator `"LLM is merging content, please wait..."`, Merge failed).
  - Updated overview empty-state fallback character name to `"Sora"` (`(window.CHARACTER && CHARACTER.name) || 'Sora'`).
- Preserved 12,807-line template, internal slot keys, routes, request methods, payload keys, cache invalidation, and navigation.
- Updated `tests/test_memory_browser_dom.js` and `tests/test_memory_browser_dom_render.py`, and ran memory UI test suite (13/13 passed). Evidence saved under `docs/verification/phase_02B_12/test_results.txt` and `EVIDENCE.md`.
- Enforced history prefix integrity via `scripts/check_history_append_only.py 5343bb58e959662fb8944c91a9928513b4535783` (PASSED).

## 2026-11-10 (Phase 2B.13: Core Portrait and Journal Views Translation)
- Translated frontend-owned UI strings in Core Portrait and Journal views (`templates/index.html`):
  - Core Portrait (`navCoreMemory`, `_renderCoreMemoryHtml`, `_renderCoreMemoryBlock`): loading/error states, title ("Core Portrait"), status ("Always injected into main chat and AttentionEngine"), block titles ("My understanding of you", "My relationship with you"), empty state ("No content yet.").
  - Journal views (`buildJournalListHtml`, `buildJournalBookHtml`, `showMiruJournalList`, `viewJournalDetail`, `_buildJournalGalleryHtml_LEGACY`, `_shareJournalAsPng`): list title/subtitle, today pending status & wait messages, legacy hints & badges, book highlights ("Memories of the Day"), narrative fallback ("(She remembers you were not around.)"), stats strip ("First active", "Last active", "N messages"), prev/next buttons ("← Previous day", "Next day →"), share button ("Share"), and error/loading toast messages.
- Preserved 12,807-line template, stored entries, narratives, Markdown, dates, counts, character names, routes, cache behavior, back targets, and escaping.
- Updated `tests/test_memory_browser_dom.js` and `tests/test_memory_browser_dom_render.py`, and ran test suites (`tests/test_memory_browser_dom_render.py`, `tests/test_journal_navigation_frontend.py`, `tests/test_mobile_notification_memory_ui.py`) — all passed successfully. Evidence saved under `docs/verification/phase_02B_13/test_results.txt` and `EVIDENCE.md`.
- Enforced history prefix integrity via `scripts/check_history_append_only.py a0e31fd458c00e765524281e872e04c8f83043ae` (PASSED).

## 2026-11-10 (Phase 2B.14: Commitments Overview and Journal Localization)
- Finalized Journal date formatting (`_journalFormatDate` returning English month and weekday) and escaped character name in Journal header (`templates/index.html`).
- Translated Commitments (DDL) tracker overview and list (`navDDLTracker`, `_loadDDLView`, `_buildDDLViewHTML`, `_buildDDLListView`, `_ddlItemCard`): headings ("Commitments"), view toggle buttons ("List", "Calendar"), add action button ("+ New"), stats badges ("Active", "Overdue", "Completed"), add form placeholders & buttons, urgency group labels ("Overdue", "Due Today", "Within 3 Days", "In Progress", "No Deadline"), completed items section & metadata ("Due", "Added"), and action button titles ("Mark complete", "Delete").
- Preserved internal identifiers, status values, routes, payloads, caching, date logic, saved user content, and 12,807-line template exact.
- Ran test suite (`tests/test_journal_navigation_frontend.py`, `tests/test_commitment_dedup.py`, `tests/test_commitment_id_stability.py`, `tests/test_mobile_notification_memory_ui.py` — 19/19 passed). Evidence saved under `docs/verification/phase_02B_14/EVIDENCE.md`.
- Enforced history prefix integrity via `scripts/check_history_append_only.py c6fa892af815d5fcda928d6af776eb791e192732` (PASSED).

## 2026-11-10 (Phase 2B.14: Commitments Overview Final Correction & DOM Verification)
- Factual correction: Full translation of `_buildDDLViewHTML`, `_buildDDLListView`, `_ddlItemCard`, and `_buildDDLCalendarView` (including buttons, view controls, add form, counts, urgency groups, calendar headers/weekdays) completed and verified in Node DOM.
- Executed `_buildDDLViewHTML` in Node with synthetic active, overdue, and completed items; verified correct HTML output containing "Commitments", "List", "Calendar", "Commitment Title", correct counts, and English item labels, with complete absence of Chinese labels.
- Verified test suite: 20/20 passed (`tests/test_memory_browser_dom_render.py`, `tests/test_journal_navigation_frontend.py`, `tests/test_commitment_dedup.py`, `tests/test_commitment_id_stability.py`, `tests/test_mobile_notification_memory_ui.py`). Evidence saved under `docs/verification/phase_02B_14/test_results.txt`.
- Enforced history prefix integrity via `scripts/check_history_append_only.py 0e1cd05d7665984df558cd99aab49ec28dd941c6` (PASSED).

## 2026-11-10 (Phase 2B.15: Commitments Calendar Localization & Samsung String Restoration)
- Translated Commitments day-detail heading in `_ddlShowDayDetail` from Chinese (`' 的承诺'`) to English (`'Commitments for ' + dateStr`), preserving date keys, Monday-first layout, navigation, status colors, and stored commitment text.
- Restored the exact Samsung background instruction string in `_showBgKeepAliveGuide()` to `'1. 设置 → 电池 → 后台使用限制 → 从不休眠应用 → 添加 Miru'`.
- Verified calendar rendering, Monday-first layout, English heading, and day-detail date passed to the handler via DOM/Node test.
- Ran focused test suite (20/20 passed: `tests/test_memory_browser_dom_render.py`, `tests/test_journal_navigation_frontend.py`, `tests/test_commitment_dedup.py`, `tests/test_commitment_id_stability.py`, `tests/test_mobile_notification_memory_ui.py`). Evidence saved under `docs/verification/phase_02B_15/test_results.txt`.
- Enforced history prefix integrity via `scripts/check_history_append_only.py 696056bb7ddaf1eacd4182c2b31929f51372dff1` (PASSED).

## 2026-11-10 (Phase 2B.16: Emotion Calendar Overview Localization)
- Translated Emotion Calendar overview UI strings in `templates/index.html` (`navEmotionCurve`, `_buildEmotionCalendarHtml`, and loading state in `_emotionDayDetail`) to English with Sora conventions:
  - Title & Subtitle: `"Emotion Calendar"`, `"Each dot represents a day: color = dominant mood, brightness = daily energy. Click any day to view its emotion river."`
  - Month/year displays & headers: English short month and year format (`"Nov 2026"`).
  - Day tooltips: `[mood] ([count] entries)`.
  - Monthly overview section: `"Monthly Overview"`, `[totalDays] days recorded`, chip counts (`[count] days`), `Monthly avg valence: [valence]`.
  - Quick action link: `"View Today's Details →"`.
  - Loading / error states: `"Loading emotion calendar..."`, `"Failed to load"`, `"Loading emotion data..."`.
- Preserved Monday-first layout, local date calculations (`_miruLocalDateKey`), month keys, day-click dates (`_emotionDayDetail`), mood codes, colors, cache keys, routes, and saved content.
- Maintained exact 12,807 line count (`templates/index.html`).
- Verified calendar renderer in Node with fixed month and synthetic mood data (`tests/test_emotion_calendar_dom.js`).
- Ran test suite (26/26 passed: `tests/test_emotion_local_date_frontend.py`, `tests/test_miru_emotion_v2.py`, `tests/test_miru_emotion_api.py`, `tests/test_mobile_notification_memory_ui.py`). Evidence saved under `docs/verification/phase_02B_16/test_results.txt`.
- Enforced history prefix integrity via `scripts/check_history_append_only.py 0b37a8a111a71192081ae53a972e37cb0f4deb97` (PASSED).

## 2026-11-10 (Phase 2B.17: Emotion River Day View Translation)
- Translated Emotion River day view UI strings in `templates/index.html` (`buildEmotionCurveHtml`, `drawMoodRiver`, `_EMO_SOURCE_GLYPHS`) to English with Sora conventions:
  - Heading & Subtitle: `"Emotion River · Today"` / `"Emotion River · YYYY-MM-DD"`, explanation of light scale ribbon / valence gradient.
  - Empty states: `"No emotion records for today"` / `"No emotion records for YYYY-MM-DD"`.
  - Summary statistics: `"Avg Valence"`, `"Avg Intensity"`, `"Peak"`, `"Trough"`, `"Records"` (with singular `"1 record"` vs plural `"N entries"` / `"N records"`).
  - Sources section: `"Sources"`, source glyph labels (`"Chat"`, `"Screenshot"`, `"Observation"`).
  - Timeline log: `"Emotion Log"`, `1 record`, `N records`, `N records · Compressed M raw entries`, `Nx repeats`.
  - Chart canvas axis poles: `"High"`, `"Low"`.
  - Hover tooltips: source label, timestamp, valence, intensity.
- Preserved chart logic, mood codes, local date calculations, smoothing, colors, and exact 12,807-line template integrity.
- Verified via Node harness (`tests/test_emotion_river_dom.js`) loading and executing the real `buildEmotionCurveHtml` parser with DOM/canvas mocks.
- Ran test suite (26/26 passed: `tests/test_emotion_local_date_frontend.py`, `tests/test_miru_emotion_v2.py`, `tests/test_miru_emotion_api.py`, `tests/test_mobile_notification_memory_ui.py`). Evidence saved under `docs/verification/phase_02B_17/test_results.txt`.
- Enforced history prefix integrity via `scripts/check_history_append_only.py fef04e781668d6e1607fdd54fa504aa9594d0081` (PASSED).

## 2026-11-10 (Phase 2B.18: My Mood Dashboard Translation)
- Translated My Mood dashboard UI strings in `templates/index.html` (`navMiruEmotion`, `buildMiruEmotionHtml`, `buildMiruEmotionRiver`) to English with Sora conventions:
  - Headers & Subtitles: `"Mood Dashboard"`, `"Mood River"`, `"Mood Log"`, trajectories description.
  - Relationship Hero card: `"Together for N days"`, `📅 First met YYYY-MM-DD`, singular/plural day labels (`"day"` / `"days"`).
  - Current mood display, valence/arousal stats, history timeline entries, and empty state (`"No mood records yet"`).
- Preserved mood descriptions, character names, mood codes, relationship dates, numeric values, color interpolation (`_miruValenceColor`), chart behavior, and exact 12,807-line template integrity.
- Verified via Node DOM harness (`tests/test_miru_emotion_dom.js`) executing the real renderers with synthetic empty and populated histories, day counts, stored mood text, numeric values, and hover tooltips.
- Ran comprehensive test suite (37/37 passed across emotion-related and core UI suites). Evidence saved under `docs/verification/phase_02B_18/test_results.txt`.
- Enforced history prefix integrity via `scripts/check_history_append_only.py 785be5045948c9c8153fc8e06416cdf77aaa62df` (PASSED).

## 2026-11-10 (Phase 2B.19: Screen Observation Permission Guides Localization)
- Translated screen-observation permission guides and modals in `templates/index.html` (`_showCaptureGuide`, `_showDesktopScreenshotGuide`, `_showClientScreenRecordingModal`, `_permModalEnableWindows`) to English with Sora conventions:
  - First-time guidance toast & browser fallback toast: `"Enable screen observation?"`, description, `"Enable"`, `"Later"` / `"Maybe later"`.
  - Client-mode modal (`_showClientScreenRecordingModal`): headings (`"Screen observation temporarily interrupted"`, `[Character] hasn't been able to see your screen`, `"Let [Character] accompany you"`), platform-specific explanations (macOS, Windows, Linux), privacy and lifecycle notes, and button labels (`"Test and Enable Screen Observation"`, `"Retest Screen Capture"`, `"Open System Settings → Screen Recording"`, `"I Have Authorized, Retry Now"`, `"Not Now"`, `"I Have Set This Up"`).
  - Native bridge test flow (`_permModalEnableWindows`): loading state (`"Testing Screen Capture"`), success feedback (`"Screen Capture Test Successful, Enabled"`), error messages, and retry actions.
- Preserved permission checks, capture defaults, native bridge calls, settings destinations, retry behavior, per-device state, and exact 12,807 line count (`templates/index.html`).
- Verified via Node DOM harness (`tests/test_capture_guide_dom.js`) exercising macOS, Windows, and Linux modal states.
- Ran comprehensive pytest regression suite (55/55 passed across capture recovery frontend, Linux settings, user settings, Windows platform, and Linux launcher). Evidence saved under `docs/verification/phase_02B_19/test_results.txt`.
- Enforced history prefix integrity via `scripts/check_history_append_only.py 9f5e9c974627919d8ee626a453a7afdcb35e732f` (PASSED).

## 2026-11-10 (Phase 2B.20: Android Background Keep-Alive Guide Localization)
- Translated the Android background keep-alive guide (`_showBgKeepAliveGuide`) in `templates/index.html` to English with Sora conventions:
  - Heading: `"Background activity settings"`.
  - Explanation: `"To ensure Miru can continuously observe the screen, please complete the following settings:"`.
  - Acknowledgment button: `"Got it"`.
  - Manufacturer-specific steps (vivo, OPPO/OnePlus/Realme, Xiaomi, Huawei/Honor, Samsung, generic fallback) translated to English with menu paths preserved, using `"Miru"` as the app identifier in Android settings.
  - Added contextual note that menu names can vary by device.
- Preserved manufacturer detection logic, the one-time display flag (`miru_bg_guide_shown`), dismiss behavior, APK update text, and native Android strings for later.
- Maintained exact 12,807 line count (`templates/index.html`).
- Created `tests/test_bg_keep_alive_guide_dom.js` and verified all 6 manufacturer branches (Samsung, Xiaomi, vivo, OPPO/OnePlus/Realme, Huawei/Honor, generic fallback) plus suppression behavior on a second call. Evidence saved under `docs/verification/phase_02B_20/test_results.txt`.
- Enforced history prefix integrity via `scripts/check_history_append_only.py 1b358aa6a55a52f831f756ac4f1aef6c6ff779fe` (PASSED).

## 2026-11-11 (Phase 2B.21: APK Update Handling Finalization)
- Translated visible text in `ApkUpdateManager.java`: install permission Toast, DownloadManager title/description, and failed-download Toast to English. APK updater code retained; installation remains manual.
- Translated frontend UI strings in `templates/index.html`: APK update banner ("New version X available", "Update"), and `_handleApkUpdateClick` feedback messages ("Downloading new version…", "Native download failed, using browser instead", "Download link copied to clipboard"). `_checkAppUpdate` returns early to disable the feature safely; download URL and metadata request flow preserved.
- Verified no mixed-language labels remain in either file. Exact 12,807-line template preserved.
- Enforced history prefix integrity via `scripts/check_history_append_only.py 06293db9f52566094e985f0d3fafae71711c0dc3` (PASSED).

## 2026-11-11 (Phase 2B.22: Native Android Notification UI Translation)
- Translated user-visible UI strings in `MiruConnectionService.java`: ongoing connection status ("Connecting...", "Reconnecting...", "Connected"), notification channels ("Miru Connection", "Miru Messages"), and notification channel descriptions ("Maintain background connection to Miru server", "Messages and care from Miru").
- Translated interactive UI strings in `MiruConnectionService.java` and `NotificationReplyReceiver.java`: quick-reply label ("Reply to Miru..."), notification action ("Reply"), and background-reply status messages ("Sending...", "Failed to send, please try again later", "Failed to send: ").
- Verified all translations via existing test suites (`tests/test_mobile_notification_memory_ui.py` - 12/12 passed) and APK update harness. Android UI strings were verified in the Java source; no device build was required for text validation.
- Enforced history prefix integrity via `scripts/check_history_append_only.py 06293db9f52566094e985f0d3fafae71711c0dc3` (PASSED).

## 2026-11-11 (Phase 2B.22: Native Android Notification UI Translation)
- Translated user-visible UI strings in `MiruConnectionService.java`: ongoing connection status ("Connecting...", "Reconnecting...", "Connected"), notification channels ("Miru Connection", "Miru Messages"), and notification channel descriptions ("Maintain background connection to Miru server", "Messages and care from Miru").
- Translated interactive UI strings in `MiruConnectionService.java` and `NotificationReplyReceiver.java`: quick-reply label ("Reply to Miru..."), notification action ("Reply"), and background-reply status messages ("Sending...", "Failed to send, please try again later", "Failed to send: ").
- Verified all translations via existing test suites (`tests/test_mobile_notification_memory_ui.py` - 12/12 passed) and APK update harness. Android UI strings were verified in the Java source; no device build was required for text validation.
- Enforced history prefix integrity via `scripts/check_history_append_only.py 06293db9f52566094e985f0d3fafae71711c0dc3` (PASSED).

## 2026-11-11 (Phase 2B.23: Android Capture and Startup UI Translation)
- Translated native Android UI strings in  and  to English:
  - :
    - Notification channel: "Miru Screen Observation", description "Miru screen observation service"
    - Paused notification: title "Miru Observation Paused", text "Tap to resume screen observation"
    - Active notification: title "Miru", text "Observing screen content", action "Stop"
  - :
    - Local service failure fallback: "Miru local service failed to start"
- Preserved notification IDs, channel IDs, permissions, capture lifecycle, and backend error messages.
- Ran mobile notification test suite (============================= test session starts ==============================
platform linux -- Python 3.11.18, pytest-9.2.0, pluggy-1.7.0
rootdir: /mnt/data/Companion/Miru
configfile: pytest.ini
plugins: anyio-4.16.0
collected 12 items

tests/test_mobile_notification_memory_ui.py ............                 [100%]

============================== 12 passed in 0.19s ==============================) — 12/12 passed.
- Enforced history prefix integrity via  (PASSED).

## 2026-11-12 (Sora Branding and UI Translation Milestone)
- Completed full audit and rebranding across web app manifest, Android launcher and activity labels, desktop product name, wallpaper labels, notifications, settings, macOS permission instructions, Android battery guides, and administrative/landing/privacy pages.
- Translated remaining first-party copy while keeping package IDs, storage keys, routes, invite formats, provisioning defaults, and upstream attribution intact.
- Ran and passed all 933 regression and platform tests successfully.
- Verified history prefix integrity via `scripts/check_history_append_only.py c10f39a` (PASSED).

## 2026-11-12 (Sora Local Chat Checkpoint & Loopback HTTP Support)
- Restored missing closing brace in `_handleApkUpdateClick` try/catch block in `templates/index.html`.
- Restored original inline JS syntax test assertion in `tests/test_owner_ai_config_frontend.py`, confirming it validates inline scripts and rejects invalid JS.
- Added loopback HTTP inference server support in `ai_config.py` for configuration save, connection test (`ping_tier`), and runtime requests (`get_tier_client`), while preserving HTTPS for remote providers.
- Added comprehensive unit tests in `tests/test_ai_config.py` covering loopback HTTP base URL generation.
- Ran test suite successfully (all targeted and regression tests passed).
- Enforced history prefix integrity via `scripts/check_history_append_only.py 46da5a11eb644cc6986bf60d5c312501990b671f` (PASSED).


## 2026-11-12 (Sora Fast Local Chat Performance Milestone & Benchmark Verification)
- Exposed Fast Local Chat (`local_text_chat_enabled`) in the settings UI (`templates/index.html` system panel) with clear guidance on falling back to full mode for images, remote providers, and tool/search requests.
- Resolved failing test in `tests/test_user_settings.py` by testing actual supported ways to reach full mode (default, image attachment, and toggling setting off) without relying on keyword guessing.
- Finalized robust benchmark script (`scripts/benchmark_chat.py`) running multiple matched synthetic turns, reporting individual and median send-to-history times and direct model latencies, and exiting nonzero on failure.
- Verified test suite execution (54/54 tests passed).
- Enforced history prefix integrity via `scripts/check_history_append_only.py 7387da6` (PASSED).

## 2026-11-13 (Phase 2B.20: Android Native & Desktop Pet Display Copy & Sora Branding Pass)
- Completed Android native Java services and notification channel display copy / rebrand (`ApkUpdateManager.java`, `MainActivity.java`, `MiruPythonRuntime.java`, `ScreenCaptureService.java`, `MiruConnectionService.java`, `NotificationReplyReceiver.java`) and desktop pet template (`templates/pet.html`) to Sora.
- Preserved package IDs (`com.miru.companion`), notification channel IDs, storage keys/paths, API contracts, bridge names, and upstream attribution.
- Confirmed internal `MiruProfileStore` persistence exceptions do not reach the UI directly.
- Verified all 54 focused platform and desktop pet tests passed successfully.
- Updated `docs/TRANSLATION_INVENTORY.md`, `docs/STATUS.md`, and created `docs/phases/PHASE_02B_20.md`.
- Enforced history prefix integrity via `scripts/check_history_append_only.py 603176d8cad991232aab21db8e7355c9147cfe14` (PASSED).

## 2026-11-13 (Phase 2B.22: Backend-Only English Translation and Sora Branding)
- Translated user-facing backend messages in `app.py`, `ai_config.py`, `core.py`, and `auth.py` to English, covering invite-code validation, login/session errors, setup errors, provisioning errors, journal errors, chat validation, and model-connection fallbacks.
- Ensured all translations preserve configured character names, user content, and upstream attribution.
- Maintained backend behavior, including routes, JSON fields, status codes, authentication, and the Clear All confirmation mechanism.
- Updated unit tests (`test_invitation_direct_login.py`, `test_ai_config.py`, `test_chat_error_copy.py`, `test_local_single_device_mode.py`, `test_client_provisioning.py`, `test_chat_preflight_routing.py`) to match English and Sora messaging.
- Verified all focused and regression unit tests passed successfully.
- Enforced history prefix integrity via `scripts/check_history_append_only.py 1e3a76ea8237efb832dd876a23a754a17e873bfc` (PASSED).
- Updated documentation (`docs/phases/PHASE_02B_22.md`, `docs/STATUS.md`, `docs/TRANSLATION_INVENTORY.md`, `docs/SESSION_LOG.md`, `docs/VERIFICATION.md`).

## 2026-11-13 (Phase 2B.23: Backend Copy Cleanup and Benchmark Error Detection)
- Translated blank-message response in `POST /api/companion/chat` (`"Please enter a message"`).
- Updated internal vision/image description failure message (`"(Image description failed)"`) and proactive trigger image tag (`"[Image: ...]"`) in `core.py`.
- Updated `scripts/benchmark_chat.py` failure detection to correctly count English fallback responses introduced in Phase 2B.22 as failed turns even when saved, while allowing valid replies containing the word "error" to pass.
- Verified changes with focused companion, chat-error, and routing test suites (25 unit tests passed).
- Enforced history prefix integrity via `scripts/check_history_append_only.py`.
- Updated documentation (`docs/phases/PHASE_02B_23.md`, `docs/STATUS.md`, `docs/TRANSLATION_INVENTORY.md`, `docs/SESSION_LOG.md`, `docs/VERIFICATION.md`).

## 2026-11-13 (Phase 2B.24: English Main Chat Prompts and Provider Diagnostics)
- Translated main chat memory retrieval preflight (`_CHAT_PREFLIGHT_PROMPT`), image placeholders, search headers, and JSON instructions in `prompt.py`.
- Translated shared agent behavior rules in `agent_behavior.md`.
- Translated provider setup diagnostics and error formatting in `_get_ai_runtime_or_raise` and `_format_ai_call_error`.
- Preserved JSON keys, enum values, tool names, memory paths, retrieval limits, routing decisions, image markers, and Sora branding.
- Verified changes with 61 focused test cases (`test_chat_preflight_routing.py`, `test_chat_error_copy.py`, `test_companion_bootstrap.py`, `test_ai_config.py`, `test_chat_archive_and_consolidate.py`).
- Enforced history prefix integrity via `scripts/check_history_append_only.py`.
- Updated documentation (`docs/phases/PHASE_02B_24.md`, `docs/STATUS.md`, `docs/TRANSLATION_INVENTORY.md`, `docs/SESSION_LOG.md`, `docs/VERIFICATION.md`).

## 2026-11-13 (Phase 2B.25: English Main Chat System Prompt Translation)
- Translated `_build_agent_system_prompt()` in `prompt.py` (identity, conversation mode, relationship context, memory, image, and tool guidance).
- Updated `tests/test_agent_modes_attention.py` and `tests/test_care_engine_persona.py` to match the translated English prompt text.
- Verified 83/83 tests passed.
- Git diff check: PASS (zero unexpected deletions, clean whitespace).
- History Prefix Integrity: Enforced by `scripts/check_history_append_only.py c648620bb4b15807d56c2cc237b1ca5648b5f9bd` (PASSED).

## 2026-11-13 (Phase 2B.26: Proactive Backend Prompts and Chat Image Compatibility)
- Translated `_PROACTIVE_RESOURCE_PLANNER_PROMPT` and `_PROACTIVE_DELIVERY_PREFLIGHT_PROMPT` in `prompt.py` to natural English with Sora branding, preserving JSON schemas, enums, tool policies, memory paths, and conditional routing logic.
- Aligned chat prompt image message guidelines with actual emitted markers (`[图片：...]`, `[Image: ...]`, `[图片]`) and failure sentinels (`(图片识别失败)`, `(Image description failed)`, etc.).
- Replaced hardcoded "Miru living with the user" with character-neutral/configured character phrasing (`{cfg.name} living with {user_label}`).
- Added focused tests verifying image formatter/system prompt compatibility and proactive planner/gatekeeper output contracts.
- Verified 85 tests across agent modes, attention, chat image history, preflight routing, and care engine persona suites.
- Git diff check: PASS.
- History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 21aab14a6373e31f63498b7638c5ba24ea3c104c` (PASSED).

## 2026-11-13 (Phase 2B.27: English Emotion Prompts and Image Guidance Correction)
- Corrected chat image instructions in `prompt.py` to separately specify usable description tags (`[图片：...]`, `[Image: ...]`), bare tags (`[图片]`, `[Image]`), and failure sentinels (`(图片识别失败)`, `(Image description failed)`).
- Strengthened compatibility tests in `tests/test_agent_modes_attention.py` to verify image guidelines and avoid contradictory instructions.
- Translated backend user emotion annotation prompts (`EMOTION_CHAT_PROMPT`, `EMOTION_SCREENSHOT_PROMPT`, rules, and judgment guidelines) in `prompt.py` to English.
- Translated companion emotion evaluation system prompt (`_build_miru_emotion_prompt()`) in `memory_prompts.py` to English.
- Updated `tests/test_miru_emotion_prompt.py` to match the translated English prompt text.
- Verified 49 unit tests across emotion, image-history, and agent-mode suites.
- Git diff check: PASS.
- History Prefix Integrity: Enforced by `scripts/check_history_append_only.py 7f731cef51c4c6e33d63f7b41896a4797a65cf1b` (PASSED).

## 2026-11-13 (Phase 2B.28: English Chat Memory and Persona Writer Prompts)
- Translated V3 chat memory prompts (`SLOT_WRITER_SYSTEM_PROMPT` and `PERSONA_WRITER_SYSTEM_PROMPT`) and associated chat builder headings, instructions, and empty-state labels in `memory_prompts_v3.py` to natural English with Sora/Miru branding.
- Preserved Pydantic schemas, JSON contracts, extraction rules, size limits, and caller contracts. Left screen-based writers, curator prompts, diary prompts, and app work outside this batch.
- Verified all 180 unit tests across memory, slot writer, persona writer, attention, and chat preflight suites passed successfully.
- Enforced history prefix integrity via `scripts/check_history_append_only.py 7c229d9ca1fba140b1eb8782b023c3f2841ecfc4` (PASSED).
- Updated documentation (`docs/phases/PHASE_02B_28.md`, `docs/STATUS.md`, `docs/SESSION_LOG.md`, `docs/VERIFICATION.md`).

## 2026-11-13 (Phase 2B.29: English Screen Memory Prompts and Writer Contract Repair)
- Repaired screen slot writer’s empty observation input contract in `memory_prompts_v3.py`: restored returning `ScreenSlotWriterOutput(skipped_reason="empty observation")` for blank/empty observations instead of `None`, with zero model calls made on empty input.
- Finished chat writer naming and translated screen memory prompts (`SCREEN_SEMANTIC_GATE_SYSTEM_PROMPT`, `SCREEN_SLOT_WRITER_SYSTEM_PROMPT`) along with associated builder-sent text to natural English with Sora/Miru branding.
- Wired chat and screen memory prompt builders and callers to use configured character name (`miru_name`).
- Preserved observation text, stored memories in original language, JSON schemas, enums, thresholds, limits, routing, capture behavior, and write rules intact.
- Verified behavior with synthetic multilingual data and mocked model calls. Focused test suite (slot writer, persona writer, screen gate, attention life scenarios, chat preflight) passed successfully (70/70 passed).
- Updated project status and documentation (`docs/phases/PHASE_02B_29.md`, `docs/STATUS.md`, `docs/SESSION_LOG.md`, `docs/VERIFICATION.md`).
- Enforced history prefix integrity via `python3 scripts/check_history_append_only.py 6ff34c0081cc687b92de66d795b7860b148c3405` (PASSED).

## 2026-11-13 (Phase 2B.30: Finish Memory Writer Translation and Configured Naming)
- Finished translating `SCREEN_SEMANTIC_GATE_SYSTEM_PROMPT` to English with Sora/Miru branding.
- Parameterized all system prompts in `memory_prompts_v3.py` to use `miru_name` instead of hardcoded "Miru".
- Updated `core.py` and `sleep_agent.py` to pass the configured `miru_name` when calling slot/persona/screen writers, ensuring consistent branding.
- Verified translation fidelity and character naming with new unit tests in `tests/test_screen_semantic_gate.py`.
- Ran full focused test suite (17/17 passed) across screen semantic gate, care engine persona, and care engine v3.
- Enforced history prefix integrity via `scripts/check_history_append_only.py 34f7d87a88cc3f3688653009448e0ae44b050d57` (PASSED).

## 2026-11-13 (Phase 2B.31: English Memory Curator Prompts)
- Translated curator planner (`CURATOR_PLANNER_SYSTEM_PROMPT`), merge executor prompt, edit executor prompt, and delete executor prompt in `memory_prompts_v2.py` from Chinese to natural English with Sora/Miru branding (`{MIRU_NAME}`).
- Preserved all decision rules and contracts (planner merge/edit/delete/no-op criteria, executor self-checks, type A/B delete placement & value checks, strict constraints, JSON keys, enum values, slot IDs, limits).
- Updated `curator.py` to dynamically load `miru_name` from character configuration and pass it to all curator calls (`call_curator_planner`, `call_curator_execute_merge`, `call_curator_execute_edit`, `call_curator_execute_delete`).
- Verified with focused curator unit test suites (`test_curator.py`, `test_curator_auto.py`, `test_curator_collision_override.py`, `test_curator_lifecycle.py`, `test_curator_v35_targeted.py`, `test_cost_routing.py`) with all 43 tests passing successfully, plus new custom `miru_name` test coverage.
- Updated documentation (`docs/phases/PHASE_02B_31.md`, `docs/STATUS.md`, `docs/SESSION_LOG.md`, `docs/VERIFICATION.md`).
- Enforced history prefix integrity via `python3 scripts/check_history_append_only.py 9fd7136dc7eb4e99d3197e4138272e18853136b9` (PASSED).
## 2026-11-13 (Phase 2B.32: English Memory Append, Compaction, and Merge Prompts)
- Translated Pass 4 append prompts (`PASS4_APPEND_SYSTEM_PROMPT` and `PASS4_APPEND_USER_TEMPLATE`), daily compactor prompts (`SLOT_DAILY_COMPACTOR_SYSTEM_PROMPT` and `SLOT_DAILY_COMPACTOR_USER_TEMPLATE`), and legacy slot merge rewrite prompts (`LEGACY_SLOT_MERGE_SYSTEM_PROMPT` and `LEGACY_SLOT_MERGE_USER_TEMPLATE`) in `memory_prompts_v2.py` to natural English.
- Preserved all JSON fields, enums, limits, paths, retry behavior, file write contracts, and literal references to `## 近期记录`.
- Parameterized all slots and compactor system prompts with `{MIRU_NAME}` and wired `miru_name` propagation in `memory_prompts_v2.py` via `_load_miru_name()`.
- Updated test assertions in `tests/test_slot_daily_compactor.py` and `tests/test_pass4_summary_truncate.py`.
- Verified execution with comprehensive unit test suites (85/85 passed).
- Enforced history prefix integrity via `scripts/check_history_append_only.py 253579ed147462bd542f43c03bbe948bc417da79` (PASSED).

## 2026-11-13 (Phase 2B.33: English Journal Prompts and Memory Template Corrections)
- Translated remaining slot maintenance request templates (`LEGACY_SLOT_MERGE_USER_TEMPLATE`, `PASS4_APPEND_USER_TEMPLATE`, `SLOT_DAILY_COMPACTOR_USER_TEMPLATE`) in `memory_prompts_v2.py` to natural English and restored character units (`characters`).
- Translated backend diary reformat prompt in `prompt.py` (`_build_diary_reformat_prompt()`) and journal generation instructions and context labels in `journal.py`.
- Described journal reflective voice without promising journal is inaccessible to the user (since backend exposes journal read routes); kept access control, storage, generation schedules, and existing journal entries unchanged.
- Verified execution with comprehensive test suites covering journal generation, slot daily compactor, Pass 4 memory append, summary truncation, and curator pipelines (all 61 tests passed successfully).
- Updated documentation (`docs/phases/PHASE_02B_33.md`, `docs/STATUS.md`, `docs/SESSION_LOG.md`, `docs/VERIFICATION.md`).
- Enforced history prefix integrity via `python3 scripts/check_history_append_only.py f4428a4b306c65fb12d9d9f7d225c91d7deec31e` (PASSED).

## 2026-11-13 (Phase 2B.34: English Bundled Persona and Journal Fallbacks)
- Localized root `soul.md` into natural English with Sora as the default character name while preserving parser headings, hint keys, and relationship-stage lookup compatibility.
- Translated journal empty-day deterministic fallback copy and Markdown export labels in `journal.py`.
- Verified via character configuration loading, chat prompt rendering, journal generation, and test suites (all 34 tests passed successfully).
- Updated documentation (`docs/phases/PHASE_02B_34.md`, `docs/STATUS.md`, `docs/SESSION_LOG.md`, `docs/VERIFICATION.md`, `docs/TRANSLATION_INVENTORY.md`).
- Enforced history prefix integrity via `python3 scripts/check_history_append_only.py 61b5d7713d74c85196ad6f988f2a9b4d29933936` (PASSED).

## 2026-11-13 (Phase 2B.35: Backend Localization Closeout)
- Corrected empty-day journal title (`A quiet day (Weekday)`) and narrative in `journal.py` to be grounded purely in the lack of recorded activity and rest/reflection, avoiding claims about screen observation, the user's whereabouts, or why they were absent.
- Translated core memory compression prompts, rules, and seed text (`persona_seed`, `human_seed`) in `core_memory.py`.
- Translated emotion annotation prompt request text and empty-state labels (`(No emotion records today)`, `(None)`, `(No distinct content in screenshot)`) in `prompt.py`.
- Verified via focused and broad test suites (all 50 tests passed successfully across journal, core memory limits, emotion prompts, attention engine, and care & presence).
- Updated translation inventory and roadmap identifying Phase 3 provider and benchmark work as the next backend milestone.
- Updated documentation (`docs/phases/PHASE_02B_35.md`, `docs/STATUS.md`, `docs/TRANSLATION_INVENTORY.md`, `docs/SESSION_LOG.md`, `docs/VERIFICATION.md`).

## 2026-11-13 (Phase 3.1: Controlled Local Chat Benchmark Baseline)
- Updated `scripts/benchmark_chat.py` to route chat requests through the actual Flask `POST /api/chat` route and confirm responses via `GET /api/chat/history` using the Flask test client and local single-device authentication (`auth.get_or_create_local_single_device_user()`).
- Added comprehensive unit tests in `tests/test_benchmark_chat.py` verifying benchmark harness success routing, history confirmation, and fallback error detection (all tests passed successfully).
- Documented benchmark execution command (`python3 scripts/benchmark_chat.py`) and noted local Ollama availability blocker (connection refused when Ollama is inactive).
- Updated roadmap (`docs/ROADMAP.md`), status (`docs/STATUS.md`), translation inventory, session log, verification log, and created `docs/phases/PHASE_03_01.md`.

## 2026-11-13 (Phase 3.1A: Verify Fast Mode and Match Benchmark Runs)
- Updated `scripts/benchmark_chat.py` to set and read back `local_text_chat_enabled` through authenticated `/api/user-settings` route for the disposable benchmark user, failing if persistence fails.
- Verified in `tests/test_benchmark_chat.py` that ordinary text resolves to `reactive_fast` in fast mode and `v4_pro` in full mode.
- Structured runner for matched comparison (identical prompt text, equivalent starting history, alternate mode order across pairs, send-to-history timing, and separate direct model latency reporting with connection error handling).
- Verified via test suite (47/47 tests passed across benchmark, chat routing, companion bootstrap, and user settings suites).
- Documented execution command (`python3 scripts/benchmark_chat.py`) and Ollama connection blocker.
- Updated documentation (`docs/phases/PHASE_03_01A.md`, `docs/STATUS.md`, `docs/SESSION_LOG.md`, `docs/VERIFICATION.md`).

## 2026-11-13 (Phase 3.1B: Verify the Benchmark Runner End to End)
- Implemented in-worker policy observation (`core._last_resolved_chat_policy`) to verify agent policy directly within the actual background chat worker with authenticated user context (`v4_pro` for full mode, `reactive_fast` for fast mode).
- Implemented genuine matched comparison in `scripts/benchmark_chat.py` using byte-identical prompt text (no timestamp suffixes), equivalent disposable history/user state, alternating execution orders across pairs (`full_first` vs `fast_first`), model warming outside timed intervals, `POST /api/chat` to `GET /api/chat/history` reply confirmation, and separate direct model latency reporting.
- Added comprehensive automated unit test coverage in `tests/test_benchmark_chat.py` (`test_benchmark_runner_end_to_end_mocked`, `test_benchmark_failure_conditions`) verifying runner execution, mode orders, reply matching, and failure detection (wrong policy, HTTP errors, missing replies, fallback responses).
- Verified all tests passed successfully (`python3 -m pytest tests/test_benchmark_chat.py`).
- Updated documentation (`docs/phases/PHASE_03_01B.md`, `docs/STATUS.md`, `docs/SESSION_LOG.md`, `docs/VERIFICATION.md`).

## 2026-11-13 (Phase 3.2: Shared Provider Configuration and Automatic Model Selection)
- Added top-level `shared` provider configuration support (`host`, `api_key`) in `ai_config.py` and `ai_config.json`.
- Implemented robust resolution precedence: Per-Tier Override → Shared Provider (endpoint and credential resolved together) → Environment Variables → Defaults.
- Implemented automatic model discovery (`discover_provider_models`) and auto-selection for chat, memory, and vision models, keeping discovery out of the per-message path and invalidating cache on connection changes (`invalidate_cache()`).
- Added administrative and owner shared configuration PATCH endpoints (`/api/admin/ai-config/shared`, `/api/owner/ai-config/shared`).
- Added comprehensive test suite in `tests/test_shared_provider.py` (all tests passed successfully).
- Noted live benchmark status details (Phase 3.1B runner imports auth before setting disposable `DATA_DIR` and reuses history across turns; live benchmark runner timings remain pending).
- Updated documentation (`docs/phases/PHASE_03_02.md`, `docs/STATUS.md`, `docs/ROADMAP.md`, `docs/SESSION_LOG.md`, `docs/VERIFICATION.md`).

## 2026-11-13 (Phase 3.2A: Shared Provider Credential and Model Selection Fixes)
- Bound credentials securely to their provider: host-only updates clear previous provider keys (`api_key = ""`) to prevent cross-provider credential leakage across shared settings, tier overrides, and environment fallbacks.
- Preserved shared inheritance after connection tests: `_persist_resolved_base_url()` now only persists resolved base URLs if the tier already has an explicit tier-specific host override, ensuring `ping_tier()` on inheriting tiers does not create unwanted overrides.
- Implemented capability-based model selection (`_discover_and_select_model`): removed discovery from ordinary config reads and chat requests, enforcing strict text and vision capability evidence checks.
- Verified with comprehensive test suites (41 tests passed across `tests/test_ai_config.py` and `tests/test_shared_provider.py`).
- Updated project documentation and status files.

## 2026-11-13 (Phase 3.2B: Keep Provider Credentials and Model Selections Together)
- Bound automatic model selections to their connection: discovered model IDs are now tracked separately from explicit overrides (`auto_model`/`auto_model_host`) in `ai_config.py`, and invalidated when the endpoint or credential changes.
- Same provider resolution for setup and runtime: `_resolve_tier()` resolves endpoint and credential as one pair for discovery, connection tests (`ping_tier`), and inference (`get_tier_client`); when the endpoint changes, the connection is left in a setup-required state unless a valid replacement credential is supplied.
- Treated omitted, blank, and null credentials consistently: `update_shared_config()` and `update_tier_config()` now accept `clear_api_key`, explicit `api_key`, and `api_key: null`/missing with the same semantics, clearing the credential on host-only updates.
- Preserved valid existing configurations, loopback HTTP, remote HTTPS, and owner authorization: loopback HTTP base URLs, remote HTTPS base URLs, and owner shared-config PATCH endpoints all keep their behavior; explicit tier overrides and ping-persisted base URLs are untouched.
- Verified with mocked clients that no request carries a credential belonging to a different endpoint: `tests/test_shared_provider.py` and `tests/test_ai_config.py` cover cross-provider key leakage, connection-change invalidation, and explicit-override preservation.
- Kept discovery out of config reads and chat requests: `discover_provider_models()` and `_discover_and_select_model()` run only during setup writes (`update_shared_config`/`update_tier_config`), never on `get_tier_config()`/`get_tier_client()`/chat requests.
- Verified that a working alternate base URL is reused by runtime calls without creating a tier override for shared settings: `ping_tier()` persists the resolved base URL only when the tier already has an explicit tier-specific host override.
- Verified test suite: 43/43 passed across `tests/test_ai_config.py` and `tests/test_shared_provider.py`.
- Enforced history prefix integrity via `python3 scripts/check_history_append_only.py 5735c90f90e579274e3ff8bcb39b051172c0a8ab` (PASSED).
- Updated documentation (`docs/phases/PHASE_03_02B.md`, `docs/STATUS.md`, `docs/SESSION_LOG.md`, `docs/VERIFICATION.md`).

## 2026-11-13 (Phase 3.2C: Provider Credential Binding and Owner API Regression)
- Unified connection resolution in `ai_config.py`: setup-time discovery, connection tests (`ping_tier`), and inference (`get_tier_client`) all share exact resolution rules via `_resolve_tier()`.
- Removed independent shared-key fallback in `update_tier_config()`. Explicit tier endpoints now use their own credentials exclusively without falling back to shared keys.
- Restored owner PATCH compatibility: existing clients sending blank/omitted fields preserve saved keys. Explicit key clearing is handled via `clear_api_key: true`. Omitted, blank, and null fields are treated consistently.
- Limited shared discovery (`update_shared_config()`) to update only inheriting tiers (tiers without explicit tier-specific host overrides).
- Added regression test `test_discovery_exact_endpoint_and_key` verifying exact endpoint and key passed to discovery.
- Test suite verification: 50/50 unit tests passed successfully across `tests/test_owner_ai_config.py`, `tests/test_shared_provider.py`, and `tests/test_ai_config.py`.
- Enforced history prefix integrity via `python3 scripts/check_history_append_only.py bc8d464616a46a90c0a926e96a30d0b189c8d9f4` (PASSED).
- Updated documentation (`docs/phases/PHASE_03_02C.md`, `docs/STATUS.md`, `docs/SESSION_LOG.md`, `docs/VERIFICATION.md`).

## 2026-11-14 (Phase 3.2D: Prevent Credential Reuse After Endpoint Change)
- Implemented effective API base URL endpoint comparison (`_is_same_endpoint`) in `ai_config.py` before provider operations (`update_shared_config`, `update_tier_config`).
- Prevented credential reuse after an endpoint change: switching to a different endpoint without a replacement key clears saved credentials (`api_key = ""`), while same-endpoint updates (including equivalent URL spellings) preserve saved credentials.
- Maintained `clear_api_key: true` as an explicit clearing mechanism.
- Invalidated automatic model selections (`auto_model`, `auto_model_host`) when the connection changes.
- Updated and verified test suites (`tests/test_shared_provider.py`, `tests/test_ai_config.py`, `tests/test_owner_ai_config.py` — 52/52 tests passed).
- Enforced history prefix integrity via `python3 scripts/check_history_append_only.py c4b9f4e9e9e6dff11463a9739b4b50a1a79fac74` (PASSED).
- Updated documentation (`docs/phases/PHASE_03_02D.md`, `docs/STATUS.md`, `docs/SESSION_LOG.md`, `docs/VERIFICATION.md`).

## 2026-11-14 (Phase 3.3 — Isolated Local Chat Benchmark and Ollama Baseline)
- Refactored `scripts/benchmark_chat.py` to lazy-import app modules (`storage`, `core`, `user_settings`, `ai_config`, `auth`, `app`) via `_import_app_modules()`, keeping module import free of app startup and filesystem side effects.
- Ensured disposable `DATA_DIR` creation prior to app module imports and verified that authentication, settings, chat history, and background writes stay under the disposable directory.
- Provided equivalent starting history and user state for each measured turn and added robust `try...finally` cleanup after success and failure.
- Added unit test coverage in `tests/test_benchmark_chat.py` (`test_benchmark_data_isolation_and_disposable_dir`) verifying data isolation and disposable directory containment.
- Documented benchmark runner execution commands and individual/median timings; live Ollama comparison recorded as blocked by inactive Ollama service (`ConnectionError` at `127.0.0.1:11434`).
- Test suite verification: 70/70 tests passed successfully across benchmark, user settings, ai config, and shared provider suites.
- Enforced history prefix integrity via `python3 scripts/check_history_append_only.py 70b52dcd2488f03124dd6d174e9374e4a30c67fc` (PASSED).
- Updated documentation (`docs/phases/PHASE_03_03.md`, `docs/STATUS.md`, `docs/SESSION_LOG.md`, `docs/VERIFICATION.md`).

## 2026-11-14 (Phase 3.3A — Finish Benchmark Isolation and Run Ollama)
- Updated `scripts/benchmark_chat.py` so each measured turn starts with fresh disposable user state (`create_fresh_disposable_user`), ensuring isolated user data directories and pristine chat histories per turn.
- Verified isolation through authenticated history route (`GET /api/chat/history`) before each turn to guarantee empty starting history.
- Fixed test suites and setting tests (`tests/test_benchmark_chat.py`) to ensure all test writes stay strictly in temporary directories (`storage.DATA_DIR`, `auth._BASE_DATA_DIR`).
- Configured separate reporting for full-mode and fast-mode medians and individual timings (`direct_full`, `sora_full`, `direct_fast`, `sora_fast`).
- Verified actual policy and exact saved reply for every turn.
- Executed benchmark runner test suite: 4/4 benchmark unit tests passed successfully.
- Live benchmark execution attempted via `.venv/bin/python scripts/benchmark_chat.py`; recorded blocker: Ollama server not running in test container (`ConnectionError` at `127.0.0.1:11434/v1`).
- Enforced history prefix integrity via `python3 scripts/check_history_append_only.py 18c26403bf25d2fae3d2e9a972bb949c53b9a2d7` (PASSED).
- Updated documentation (`docs/phases/PHASE_03_03A.md`, `docs/STATUS.md`, `docs/SESSION_LOG.md`, `docs/VERIFICATION.md`).

## 2026-11-14 (Phase 3.3B — Measure Live Local Chat)
- Confirmed `ollama list` and active Ollama service availability for `qwen2.5:1.5b-instruct`.
- Executed `.venv/bin/python scripts/benchmark_chat.py` under matched conditions (identical prompt, disposable user state per turn, alternating execution order across pairs).
- Verified both Full Mode (`v4_pro`) and Fast Mode (`reactive_fast`) completed successfully with correct policies and exact saved replies verified via `/api/chat/history`.
- Recorded live benchmark timings and separate medians:
  - Full Mode Direct — Individual: `[5.54s, 106.90s]` | Median: `56.22s`
  - Full Mode Sora Send-to-History — Individual: `[39.45s, 450.80s]` | Median: `245.12s`
  - Fast Mode Direct — Individual: `[97.83s, 128.39s]` | Median: `113.11s`
  - Fast Mode Sora Send-to-History — Individual: `[55.21s, 120.39s]` | Median: `87.80s`
- Overall Success: True (4/4 turns passed).
- Enforced history prefix integrity via `python3 scripts/check_history_append_only.py 5dd707a0084833bf6c0d6c0bb247c23b485ed9f1` (PASSED).
- Updated documentation (`docs/phases/PHASE_03_03B.md`, `docs/STATUS.md`, `docs/SESSION_LOG.md`, `docs/VERIFICATION.md`).

## 2026-11-16 — Phase 3.4 local chat latency diagnosis

- Added opt-in `--timing` traces keyed to the exact benchmark turn. Existing chat policy, prompts, and retry behavior are unchanged.
- The project volume was unavailable. Used a temporary checkout from the verified Phase 3.3B commit `e69d08b67dd35e76d0457821e0b041e82a4cbf84` and a temporary virtual environment.
- All four warmed local Ollama turns completed. The main agent call dominated both modes, and Ollama logged input truncation and request timeouts. The [Phase 3.4 record](phases/PHASE_03_04.md) contains the per-turn durations and retry evidence.
- Handoff: the checkpoint was validated and committed locally. HTTPS push lacked GitHub credentials, and the connected GitHub integration returned HTTP 403 on the first blob write. Publish this commit from an authenticated checkout. The next experiment is a compact fast-mode prompt with an explicit output-token cap, retaining the configured persona and recent conversation context.

## 2026-11-16 — Phase 3.5 compact fast local chat

- Replaced the opt-in loopback text turn's full agent prompt with a bounded persona and recent-history prompt. Kept the default full mode and existing reply delivery.
- Verified 61 focused tests and two successful live Ollama turns. Each took one inference request. Send-to-history median was 3.12 s.
- Publishing remains pending. Use the cumulative Phase 3.5 bundle, which includes the local Phase 3.4 commit and both phase records. See [Phase 3.5](phases/PHASE_03_05.md).

## 2026-11-16 — Phase 4.1 offline push-to-talk transcription

- Added an authenticated transcription endpoint for short PCM WAV uploads and optional offline Vosk setup. The transcript is returned for review and chat sending remains a separate action.
- Verified 41 focused tests, including real local recognition of a synthetic English sentence in 2.25 s and an empty transcript for silence.
- Publishing remains pending. The cumulative Phase 4.1 bundle includes Phases 3.4 and 3.5. Continue with local speech synthesis after this checkpoint. See [Phase 4.1](phases/PHASE_04_01.md).

## 2026-11-16 — Phase 4.2 offline speech synthesis

- Added an authenticated WAV endpoint for the caller's saved assistant replies, using the optional local Piper CLI. No playback is started by the server.
- Verified 50 focused tests, including a real Piper run producing 2.84 s of WAV audio in 1.42 s and a real offline Vosk regression.
- Publishing remains pending. The cumulative bundle includes all work through Phase 4.2. Next, verify transcription, chat, and synthesis as one offline voice turn. See [Phase 4.2](phases/PHASE_04_02.md).

## 2026-11-16 — Phase 4.3 offline voice turn

- Verified a real local voice turn from a synthetic recording through Vosk, opt-in fast chat with Ollama, and Piper synthesis for the exact saved reply.
- The end-to-end test passed in a total pipeline time of 16.14 s. All 50 separate regression tests passed.
- The cumulative Phase 4.3 bundle preserves all unpublished phases. See [Phase 4.3](phases/PHASE_04_03.md) for the Claude Code handoff.

## 2026-11-16 — Phase 4.4 local speech delivery styles

- Restored Phase 4.3 from its saved cumulative bundle in a fresh temporary checkout.
- Added three request-scoped pacing presets to saved-reply playback and verified each with real local Piper.
- GitHub publishing remains pending. The cumulative Phase 4.4 bundle includes the new checkpoint and earlier unpublished phases. See [Phase 4.4](phases/PHASE_04_04.md).

## 2026-11-16 (Phase 4.5)

Added authenticated offline wake detection for submitted short WAV clips. Verified the route with the real small English Vosk model and saved instructions in [Phase 4.5](phases/PHASE_04_05.md). Client microphone work remains deferred.

## 2026-11-16 (Phase 4.6)

Added an on-request camera-frame API with bounded uploads, in-memory normalization, and loopback-only vision transport. Verified the Flask route with a local HTTP test double. See [Phase 4.6](phases/PHASE_04_06.md) for the handoff and pending real-model check.

## 2026-11-16 (Phase 4.7)

Ran the authenticated camera route against CPU-only Ollama with cloud features disabled. Moondream identified a red square and a blue circle in generated images. Added a rerunnable live integration test and stopped the temporary server. See [Phase 4.7](phases/PHASE_04_07.md).

## 2026-11-16 (Phase 6.1)

Audited shared memory and verified two clients reading and writing one account's storage. Chose the existing laptop account as the source of truth. Documented the inherited pairing and transport gaps in [Phase 6.1](phases/PHASE_06_01.md).

## 2026-11-16 (Phase 4.8)

Returned to Phase 4 to audit personality and voice. Found that fast chat leaves out core memory and confirmed that Piper delivery styles are selected per request. Reran the real offline voice loop. Phase 5 remains deferred to the app stage. Phase 6 remains paused after the shared-memory audit.

## 2026-11-16 (Phase 4.9)

Added bounded core-memory excerpts to fast local text chat. Verified account isolation and a single reply-generation call through two real Ollama turns. See [Phase 4.9](phases/PHASE_04_09.md).

## 2026-11-16 (Phase 4.10)

Refined the bundled Sora persona and applied the shared dialogue rule to full and fast chat. Live testing exposed a false camera claim in fast chat. Made the text-only scope explicit and verified the rerun. See [Phase 4.10](phases/PHASE_04_10.md).

## 2026-11-16 (Phase 4.11)

Generated neutral, warm, and playful Piper WAVs from the same synthetic Sora line. Saved the samples beside the Git bundle for owner listening. See [Phase 4.11](phases/PHASE_04_11.md).

## 2026-11-16 (Phase 4.12)

The owner requested a more expressive voice. Auditioned Silencio-2 with bundled voices and generated playful, soft, thoughtful, and angry takes on the laptop CPU. See [Phase 4.12](phases/PHASE_04_12.md).

## 2026-11-16 (Phase 4.12A)

The owner asked to compare female voices for Sora. Checked the reference metadata and generated matched reels for the two bundled female speakers and Alba's published casual voice. See [Phase 4.12A](phases/PHASE_04_12A.md).

## 2026-11-16 (Phase 4.13)

Tried Supertonic 3 after the owner reported poor Silencio-2 audio quality. Generated five female voice options and checked the waveforms and transcripts. Left the anger-tagged takes out of the shortlist because they spoke the tag. See [Phase 4.13](phases/PHASE_04_13.md).

## 2026-11-16 (Phase 4.14)

The owner found the prior samples emotionless. Restored the temporary checkout, completed the NeuTTS-2E codec download, and rendered a matched emotion comparison using a dedicated emotion control. See [Phase 4.14](phases/PHASE_04_14.md).

## 2026-11-17 (Phase 4.14 owner review)

The owner accepted the NeuTTS-2E audition for now and said the emotional delivery still sounds like reading. Recorded Sophie as the provisional voice for the upcoming integration. The running app has not switched providers.

## 2026-11-17 (Phase 4.15)

Responded to the owner's rejection of the extended NeuTTS scene with a local Qwen VoiceDesign test. Built the native CPU runtime and verified one uninterrupted worry-to-relief take. See [Phase 4.15](phases/PHASE_04_15.md).

## 2026-11-17 (Phase 4.15 owner approval)

The owner selected the Qwen VoiceDesign take as Sora's final voice. Recorded the artifact checksum and original generation settings. No live provider change was made.

## 2026-11-17 — Phase 4.16

Connected Sora's approved voice reference to the local authenticated speech backend. Used the pinned Qwen3-TTS 0.6B Base CPU runtime and encoded the exact approved sample once. Verified a real new local chat reply rendered as WAV. Saved the runtime kit, example audio, and handoff bundle outside Git. See [Phase 4.16](phases/PHASE_04_16.md).

## 2026-11-17 — Phase 4.17

Added a reusable Intel Vulkan worker for the owner's approved Qwen voice and checked two replies through the authenticated speech endpoint. The preserved model and exact reference are recorded in [Phase 4.17](phases/PHASE_04_17.md).

## 2026-11-17 — Phase 4.18

Rendered a continuous 20-second audition using the approved Qwen voice. Trialed Vulkan submission size and sampling settings. The optional 256-node setting lowered the short-reply median to 22.18 seconds, compared with 24.51 seconds on the follow-up baseline. The matched WAVs were byte-identical. See [Phase 4.18](phases/PHASE_04_18.md).

## 2026-11-17 — Phase 4.19

Added an account-scoped replay cache for the approved resident Qwen voice and generated a thirteen-scene audition. The 1.37 ms replay median improves playback of a rendered reply. The same reply took 23.18 seconds to generate the first time. See [Phase 4.19](phases/PHASE_04_19.md).

## 2026-11-17 — Phase 4.20

Auditioned Chatterbox Nano offline with the approved Sora reference, using the same sentence in four delivery conditions. Warm CPU synthesis took 14.45–17.18 seconds per take. See [Phase 4.20](phases/PHASE_04_20.md).

## 2026-11-17 — Phase 4.21

Rendered eight different dialogue lines with Chatterbox Nano and benchmarked thread count, decoder steps and dynamic int8. Four threads and one floating-point decoder step improved short synthesis, with the complete reply still taking about eight seconds. The int8 trials lost the second clause of the benchmark reply. See [Phase 4.21](phases/PHASE_04_21.md).

## 2026-11-17 — Phase 4.22

Ran the official Liquid Audio Q4_0 CPU runner offline in an isolated network namespace. Recorded spoken-input responses, streaming latency at two and four threads, and a separate female TTS audition. See [Phase 4.22](phases/PHASE_04_22.md).

## 2026-11-17 — Liquid Audio tone comparison

Recorded the owner's tentative preference for Liquid's chat voice and produced a contrast reel from celebration, a playful situation and reassurance. See [Phase 4.22](phases/PHASE_04_22.md#follow-up-tone-comparison).

## 2026-11-18 — Short-turn Liquid Audio latency

Compared concise requests in Liquid's spoken-input and text-input chat modes with dedicated female TTS. Two ready-text lines started smoothly in about one second. The best complete chat path still needed 3.70 seconds before smooth audible playback. See [Phase 4.22](phases/PHASE_04_22.md#short-turn-latency-comparison).

## 2026-11-18 — Phase 4.23

Benchmarked incremental Vosk transcription feeding Liquid's preferred chat voice. First voiced chunks arrived sooner in all three comparisons, while smooth playback took longer on two. See [Phase 4.23](phases/PHASE_04_23.md).

## 2026-11-18 — Phase 4.24

Built a Vulkan-enabled Liquid runner and tested the owner's selected chat voice on the HD 620 and CPU using the same three fixtures and both input paths. The GPU took longer to start smooth playback on all six matched turns. See [Phase 4.24](phases/PHASE_04_24.md).

## 2026-11-19 — Phase 4.25

Compiled an ARM64 Liquid runner with dot-product and FP16 support and ran the approved voice on the owner's USB-connected Motorola phone. Verified model hashes and measured 18 replies across three runs. Corrected runner thread placement after a slow repeated warmup. Median estimated smooth starts were 2.49 seconds from saved text and 3.20 seconds from audio, with most replies still above the two-second goal. Stopped the phone processes and removed temporary model files. See [Phase 4.25](phases/PHASE_04_25.md).

## 2026-11-20 — Phase 4.26

Implemented and verified a live terminal voice loop with laptop capture and local recognition, phone Liquid generation, buffered playback, Enter interruption and quit controls. The owner confirmed hearing a response. Corrected Android affinity changes, an early silence cutoff and subprocess stdin ownership. The confirmed turn started playback 2.97 seconds after capture/recognition. Longer replies still showed starvation, and persona/memory integration remains next. Prior pending checkpoints were published to origin using transient authentication. See [Phase 4.26](phases/PHASE_04_26.md).

## 2026-11-20 — Phase 4.27: account-scoped live voice

Starting from a51890e, integrated active character, bounded identity/core memory and recent history into the terminal voice pipeline. Direct Liquid recall probes failed, so the configured local chat model now composes replies and a private pinned-runner extension voices exact reply text in Liquid interleaved mode. Fixed the forced-speech token prefix/lifetime after an initial long probe stalled. Built and verified the Android runner, four identity/memory turns, completed-history persistence, interruption during reasoning/playback and successful recovery. Playback timings were 23.17 s initially and 6.42–9.39 s on subsequent turns; starvation and quality limitations remain documented. Changed the ignored local model selection from unavailable llama3 to installed qwen2.5:1.5b-instruct; provider binding was preserved and configuration backed up privately. Added a disposable-data verification runner and tests. No app UI or upstream publication.

A standalone legacy test earlier pruned one local journal index link outside its intended temporary path. Restored the link from its surviving journal filename; original descriptive wording/layout is unverified. Journal contents were untouched. Incident and private recovery paths are recorded in PHASE_04_27.md. Subsequent standalone comparisons used disposable data and found identical existing failures in baseline/current code. No blanket "no risk" or full-suite pass claim is made.

## 2026-11-20 — Phase 4.28: startup and playback latency controls

Started from e7cfccf. Measured old/new voice prompts and fixed-sentence buffering using disposable synthetic data. Reduced duplicate voice instructions (1,850 to 1,533 bytes in the fixture), added account-scoped one-token prefill before Listening, separate first-token/setup metrics and short-reply buffer selection. Real identity/memory/restart checks passed; cold prefill took 16.85 s, followed by playback starts of 7.03/3.88/6.67/7.13 s. Fixed-sentence short playback started roughly one second earlier; occasional estimated gaps remain. Larger streaming reserves did not reliably solve long-reply gaps. Complete buffering retained identical speech PCM but delayed a long sample's start to 17.32 s, so it is opt-in rather than the default. Added reproducible playback benchmarking and bounded/cancellable complete buffering. No voice/model replacement or app work.

146 targeted tests passed, 7 skipped and 2 existing legacy-wrapper warnings. Actual isolated CLI replay exited 0 and saved two messages with startup/turn reports. Its Vosk transcript lost words, so it validates the pipeline rather than recognition accuracy. All benchmark data was disposable; prior production-data incident details remain in Phase 4.27. Exact results and remaining limitations are in PHASE_04_28.md and docs/verification/phase_04_28/. Next proposed work is sentence-boundary speech pipelining, not a claim of live two-second readiness.

## 2026-11-20 — Phase 4.29: experimental sentence streaming

From 8e0a018, implemented bounded sentence callbacks, a four-item speech queue, one playback process, complete-turn persistence and coordinated cancellation. Added an experimental CLI flag, conservative boundary tests and reproducible matched comparisons. Final controlled starts improved from 4.92/5.33 s to 2.09/3.31 s, but finishes worsened to 24.42/25.61 s and a possible repeated phrase was flagged. Mode remains off by default, with quality review pending; the two-second conversation goal is unmet.

An initial memory check exceeded the audio limit on a short forced utterance. Fresh explicit-reading conditioning completed it; a cancelled-request probe also exposed native output modality persisting across reset. Corrected the private runner reset, rebuilt and verified four memory checks plus real reasoning/playback cancellation and recovery. Reading context is not a general quality solution: final audio was longer and a conversational-context probe is retained as a future lead. No failed turn was intentionally saved; unit tests enforce that boundary. Exact results/failed attempts and limitations are in PHASE_04_29.md and docs/verification/phase_04_29/. No production data was used by these fixtures, and app work remains deferred.

## 2026-11-20 — Phase 4.30: continuous speech context

From a1c2dd2, replaced sentence-reset experiments with a new optional single native text-input session while retaining existing defaults. Added bounded native input/control routes, ready signalling, stable token prefixes, explicit finalization and a Python controller/brain raw-text callback. The first native attempt deadlocked behind the original single HTTP handler; three handlers now allow stream/input/cancel while inference remains single-worker. An initial immediate-cancel retry found HTTP 409 during native cleanup; bounded retry fixed the observed recovery case. Whitespace is canonicalized consistently with full replies, and failures do not save partial exchanges.

Two matched pairs started continuous playback at 2.87/2.46 s versus 5.07/6.46 s, and finished sooner. Generated audio matched whole-context PCM exactly in both pairs and in independent native protocol checks. Real identity/core-memory/restart checks passed, as did actual cancellation/recovery. Estimated gaps remain and listening approval is pending, so the new mode is opt-in. 188 targeted tests passed, 7 skipped and 2 existing warnings. Exact commands, failure history, bounds and evidence are in PHASE_04_30.md. All test data was disposable or fixed synthetic content, and app work remains deferred.

## 2026-11-21 — Phase 4.31 playback diagnosis

Started from d3848df. Added synthetic virtual monitor capture and waveform alignment with confidence checks, plus read-only phone throughput profiling. Measured short streaming delays and validated the full-buffer long control. Phone generation remained slower than playback, with substantial run-to-run variation. Long streaming alignment was inconclusive. Kept voice playback defaults and added the pinned optional diagnostic dependency inside the project virtual environment. See PHASE_04_31.md for results and reproduction.

## 2026-11-21 — Phase 4.32 Motorola Liquid CPU comparison

Started from 19ca2f5. Added optional per-session CPU profiles to the existing runner and a reproducible phone benchmark. An initial pilot stopped when the observed mask differed from the requested one. The completed comparisons recorded affinity snapshots and kept mismatched trials out of candidate selection. Three and four threads on mask f0 tied at 1.99 wall seconds per second of short speech. The long comparison remained slower than playback and had an affinity mismatch in the four-thread control. Kept the runtime default. All PCM hashes matched within each of the two fixtures.

## 2026-11-21 — Phase 4.33 Liquid profile and stock voice search

Started from 804e020. Profiled Liquid on the Motorola with native sampler and detokenization timing. Restored the original source and binary after measuring. Liquid stayed slower than playback. Auditioned Kokoro, Kitten Nano and Piper Amy Low on the laptop using their released model settings. Amy generated a 15-second clip in about 1.6 seconds and three warm local chat replies started playback in 3.08–5.04 seconds. Saved a new six-line audition for owner review. The alternate benchmark used synthetic inputs and did not change Sora's runtime voice.

## 2026-11-21 — Phase 4.34 expressive KittenTTS 2 audition

Started from e48d244. The owner rejected Piper Amy Low's delivery. Generated Kiki's tender, stern, and playful takes with the released CPU model in an isolated offline run. The same-line comparison preserved the spoken words in both takes. All completed takes were over 21 times slower than playback. Saved the audition, timings, and local reproduction command in the phase record.

## 2026-11-22 — Phase 4.42 Gwen live speech

The owner chose to continue with Gwen. Benchmarked four chunk ceilings and the stock control on the Moto G Stylus 5G (2024). Chose 256 frames, added a warmed standalone PCM worker, and collected a four-style audition on the Motorola. Model weights and delivery settings were preserved. See PHASE_04_42.md for results and setup.

## 2026-11-22 — Phase 4.45 Liquid voice reference approved

Regenerated the missing audition using the saved Liquid model in its default interleaved conversation mode. The owner approved the full 42.5-second reel for voice and emotional delivery. Saved a verified local copy and recorded its checksum and source. No voice settings changed.

## 2026-11-22 — Phase 4.46 Liquid performance on Motorola

Replayed the owner-approved reference prompts on the stock Android runner. Compared direct spoken input with text input and tried a staged ARM CPU backend. The stock path still misses the live-chat timing goal. The alternative produced invalid audio, so the timed gain was excluded. The approved reel and runtime defaults were preserved.

## 2026-11-22 — Phase 4.47 reference-conditioned voice tests

Tested Sopro V2 Turbo and LuxTTS using examples from the owner-approved Liquid reel. Sopro preserved the test words but missed the startup target. LuxTTS also missed startup and truncated a short reply. No voice change selected.

## 2026-11-22 — Phase 4.48 native Sopro streaming

Benchmarked the same Sopro checkpoint and Liquid references through audio.cpp. Four warmed CPU threads reached an estimated continuous audible start of 0.96–1.30 s. Generated a listening sample. Voice fit and end-to-end chat timing remain pending.

## 2026-11-22 — Phase 4.49 Sopro local conversation trial

Added explicit native Sopro options to the terminal prototype. Prerecorded input and two microphone turns reached playback and persisted one exchange each in disposable storage. The owner heard the first reply and requested a repeat with a clearer speech cue. Both microphone turns reached the capture limit and mistranscribed the intended phrases. Full live latency and continuity remain unresolved.

## 2026-11-22 — Phase 4.50 Motorola microphone trial

Tested the Motorola microphone over USB. Unreliable live sink routing was bypassed with a disposable capture and replay. The laptop recognized the intended phrase on one repetition and played a local Sopro reply. Live microphone streaming remains pending.

## 2026-11-22 — Phase 4.51 live Motorola microphone

Verified a live Motorola USB microphone turn with direct PCM input. Recognition missed the final word. Sopro started laptop playback 5.93 seconds after estimated speech end. No live audio was retained. See PHASE_04_51.md.

## 2026-11-22 — Phase 4.52 sentence endings and latency

Reproduced a clipped ending after a one-second synthetic pause and separated it from Vosk errors on complete audio. Added a diagnostic silence setting with the 900 ms default and split microphone, chat, and Sopro timings. No microphone was opened. See PHASE_04_52.md.

## 2026-11-22 — Phase 4.53 Sopro sentence streaming comparison

Compared the same three recorded Qwen replies using whole-reply synthesis and separate Sopro calls per sentence. Splitting started the two longer replies earlier and added long gaps, so the terminal prototype continues using whole replies. See PHASE_04_53.md.

## 2026-11-23 — Phase 4.54 short voice replies

Tested six real local Qwen and Sopro replies through a muted sink. The owner set Motorola voice quality as the priority and accepts slower laptop delivery. See PHASE_04_54.md.

## 2026-11-23 — Phase 4.55 Motorola voice audition

Built a private test APK, verified its 20 assets on the Motorola and played three fully on-device Sopro readings. The owner approved the delivery. Preserved the exact build and output as the phone quality baseline. See PHASE_04_55.md.

## 2026-11-23 — Phase 4.56 Motorola acceleration

Tested acoustic GPU, GPU speech-token generation and native ARM streaming. Warmed native synthesis approached two seconds from ready text. The real chat pipeline still missed the two-second target before recognition time. See PHASE_04_56.md.

## 2026-11-23 — Phase 4.57 Motorola mic-to-speaker trial

Measured a live turn from the Motorola microphone through local inference and back to its speaker. The owner reported the same feel in the native reply. The actual turn took 6.88 seconds and the recognizer misheard the test phrase. See PHASE_04_57.md.

## 2026-11-23 — Phase 4.58 Motorola recognition

Compared four offline recognizers and two speech detectors. The chosen Whisper trial heard the full live test sentence and started chat sooner, with speaker onset still around seven seconds. See PHASE_04_58.md.

## 2026-11-23 — Phase 4.59 Motorola reply preparation

Tested preparing local Qwen replies during the existing silence window. The draft was reusable only after exact transcript and context validation. The Motorola synthetic speaker replay and two warm PCM pairs showed no repeatable latency gain. The prototype stays experimental. See PHASE_04_59.md.

## 2026-11-23 — Phase 4.60 native Sopro startup profile

Profiled the approved native Sopro voice on the Motorola with a fixed line. Isolated cold voice preparation from warm synthesis and separated semantic, acoustic and vocoder work. Phase 4.60 identifies the acoustic stage as the largest warm cost. See PHASE_04_60.md.

## 2026-11-23 — Phase 4.61 Motorola acoustic startup

Tested acoustic graph reuse and faster-core scheduling on the Motorola. The small graph-cache gain cost about 70 MiB of resident memory. Faster-core scheduling shortened fixed-text speaker onset and preserved the generated audio. See PHASE_04_61.md.

## 2026-11-23 — Phase 4.62 Motorola continuity and full-turn verification

Tested a primed Android player and a larger initial buffer, then compared CPU modes through four complete synthetic voice turns. The faster-core runs played the approved voice with zero reported underruns. See PHASE_04_62.md.

## 2026-11-23 — Phase 4.63 Motorola first-sentence delivery

Compared whole-reply Sopro synthesis with the experimental sentence scheduler through the Motorola speaker. Sentence scheduling reached the speaker sooner but stalled before the next sentence, so whole-reply synthesis remains the default. See PHASE_04_63.md.

## 2026-11-23 — Phase 4.64 complete reply timing

Compared automatic, two-thread and four-thread Ollama settings with identical Sora prompts, then replayed the winning configuration on the Motorola. Four threads gave earlier completion and retained whole-reply speech. See PHASE_04_64.md.

## 2026-11-23 — Phase 4.65 Ollama terminal voice and sustained replay

Added --ollama-threads to terminal voice and used the production voice brain in a sustained Motorola replay. The final session preserved six exchanges and recalled the favorite color. See PHASE_04_65.md.

## 2026-11-23 — Phase 4.66 phone-only voice feasibility

Ran recognition, Qwen and the approved voice entirely on the Motorola with five prerecorded turns. The phone-only test confirmed recent memory and continuous playback. The two-second target still needs a different architecture. See PHASE_04_66.md.

## 2026-11-24 — Phase 4.67 Android direct audio screening

Screened LFM3-Audio as a direct offline speech-to-speech architecture on the Motorola. The first PCM arrived quickly, and useful speech remained too slow. Rejected the test build and kept Sopro. See PHASE_04_67.md.

## 2026-11-24 — Phase 6.2 private pairing and shared memory

Resumed Phase 6 with independent phone pairing. The physical Motorola saved a note and chat in the laptop account over USB. Local Qwen recalled the shared detail after restarting the laptop backend. See PHASE_06_02.md.

## 2026-11-24 — Phase 6.3 shared memory over private Wi-Fi

Added a restricted private HTTPS listener and verified physical Motorola pairing, shared note storage and laptop recall over Wi-Fi. The first test port was blocked by the firewall. The successful run used a free already-permitted port with a test peer restriction and no firewall changes. See PHASE_06_03.md.

## 2026-11-24 — Phase 6.4 persistent Android pairing

Added a native private-pairing client and encrypted Android Keystore profile. Tested on the Motorola over Wi-Fi in a separate package. See PHASE_06_04.md.

## 2026-11-24 — Phase 6.5

Verified Android certificate import against the laptop fingerprint on the Motorola. The rejected imports left the code usable and did not clear a saved pairing. Preserved the existing app and removed the separate test APK. See [Phase 6.5](phases/PHASE_06_05.md).

## 2026-11-24 — Phase 6.6

Added laptop pairing management commands and verified the full issue, list and revoke flow with the Motorola on private Wi-Fi. See [Phase 6.6](phases/PHASE_06_06.md).

## 2026-11-24 — Phase 7.1

Added the local notes API. Verified that notes created on either device were visible to the other and survived a backend restart. Revoking the phone left laptop note access working. See [Phase 7.1](phases/PHASE_07_01.md).

## 2026-11-24 — Phase 7.2

Added note editing and deletion with revision checks and in-place migration. Verified the cross-device flow on the Motorola. See [Phase 7.2](phases/PHASE_07_02.md).

## 2026-11-24 — Phase 7.3

Added explicit note commands to the chat backend and verified shared notes and revision checks on the Motorola. See [Phase 7.3](phases/PHASE_07_03.md).

## 2026-11-24 — Phase 7.4

Verified review drafts for calls and SMS over direct Wi-Fi with the Motorola. See [Phase 7.4](phases/PHASE_07_04.md).

## 2026-11-24 — Phase 7.5

Verified native Android draft retrieval and dismissal on the Motorola with the saved pairing profile. See [Phase 7.5](phases/PHASE_07_05.md).

## 2026-11-24 — Phase 7.6

Verified laptop chat commands for preparing phone drafts on private Wi-Fi. See [Phase 7.6](phases/PHASE_07_06.md).

## 2026-11-24 — Phase 8.1

Audited built-in tools and MCP wiring, and defined the proposal-to-approval sequence for runnable skills. See [Phase 8.1](phases/PHASE_08_01.md).

## 2026-11-24 — Phase 8.2

Added the authenticated local proposal store. Verified immutable versions, duplicate retries and restart persistence. See [Phase 8.2](phases/PHASE_08_02.md).

## 2026-11-25 — Phase 8.3

Added explicit owner approval of a proposal version and digest. Verified restart persistence and that later revisions remain pending. See [Phase 8.3](phases/PHASE_08_03.md).

## 2026-11-25 — Phase 8.4

Added explicit invocation of approved checklist proposals. Verified execution after restart and rejection of pending versions. See [Phase 8.4](phases/PHASE_08_04.md).

## 2026-11-25 — Phase 8.5

Added owner disablement and exact-version restoration. Verified persistence after restarting the loopback backend. See [Phase 8.5](phases/PHASE_08_05.md).

## 2026-11-25 — Phase 8.6

Added the laptop skill management CLI and verified the full workflow against a disposable loopback backend. See [Phase 8.6](phases/PHASE_08_06.md).

## 2026-11-25 — Phase 8.7

Verified the synthetic skill preview and adopted Motorola-first delivery. The next milestone moves verification to the Android embedded backend. See [Phase 8.7](phases/PHASE_08_07.md).

## 2026-11-25 — Phone-first phase 1

Verified local note creation and restart persistence on the Motorola using a disposable embedded APK. See [Phone-first phase 1](phases/PHASE_PHONE_01.md).

## 2026-11-25 — Phone-first phase 2

Built the full Android debug APK with Python 3.12 and verified a cached offline rebuild. The Motorola disconnected before installation. See [Phone-first phase 2](phases/PHASE_PHONE_02.md).

## 2026-11-25 — Phone-first phase 2 Motorola verification

The Motorola reconnected and passed the full Python 3.12 debug APK notes test. Removed the temporary app and its disposable data. See [Phone-first phase 2](phases/PHASE_PHONE_02.md).

## 2026-11-25 — Phone-first phase 3

Measured real app chat on the Motorola with an Android-local Qwen server. Verified saved replies and recall after restart. See [Phone-first phase 3](phases/PHASE_PHONE_03.md).

## 2026-11-27 — Phone-first phase 4 — Completed Android chat turns

Added explicit completed-turn scheduling and measured four matched text pairs on the physical Motorola. The median paired saving was 1.455 seconds. Saved the [phase handoff](phases/PHASE_PHONE_04.md) and raw timings. The next phase measures realistic phone voice turns.

## 2026-11-27 — Phone-first phase 5 — Embedded app voice timings

Connected the completed-turn chat route to the on-device voice benchmark. All five replays spoke the exact saved reply. Median speech end to speaker onset was 8.02 seconds. One 17-second reply had nine underruns. Recorded the [phase handoff](phases/PHASE_PHONE_05.md) for the short spoken-reply follow-up.

## 2026-11-27 — Phone-first phase 6 — Short spoken replies

Added an opt-in voice reply prompt for completed Android-local turns and measured both modes across five paired replays. Both retained recall and had zero underruns. The onset median was 7.10 seconds for text copy and 7.33 seconds for spoken copy. Saved the [phase handoff](phases/PHASE_PHONE_06.md).

## 2026-11-27 — Phone-first phase 7 — Push-to-talk prototype

The owner spoke into the Motorola and confirmed hearing the approved voice answer. The device logged 4.54 seconds from release to first speech and no underruns. The transcript missed part of the fixture. Saved the [phase handoff](phases/PHASE_PHONE_07.md) and removed the temporary device runtime.

## 2026-11-27 — Phone-first phase 8 — Paired recognition check

Compared two Whisper decoders on identical Motorola microphone clips. Both recognized all three live phrases and the owner heard all three replies. Tiny decoded faster and matched one more prerecorded control. Saved the [phase handoff](phases/PHASE_PHONE_08.md).

## 2026-11-27 — Phone-first phase 9 — First voice reply warmup

Verified the Android-only warmup route with two cold and two prewarmed sessions. Median first speaker onset moved from 8.622 to 4.631 seconds after release. The median warmup request took 3.747 seconds. Saved the [phase handoff](phases/PHASE_PHONE_09.md).

## 2026-11-27 — Phone-first phase 10 — Warmup on voice-screen entry

Added the debug voice screen and verified automatic warmup on the Motorola. An early press opened the recorder during warmup. The owner heard a later live reply 4.78 seconds after release. Saved the [phase handoff](phases/PHASE_PHONE_10.md).

## 2026-11-27 — Phone-first phase 11 — App-owned Android voice runtime

The Motorola debug app started all voice workers, played a synthetic reply, stopped its workers on exit and reopened with chat history intact. Force-stop also removed the workers. Saved the [phase handoff](phases/PHASE_PHONE_11.md).

## 2026-11-28 — Phone-first phase 12 — Model import and unplugged voice

The debug app installed the model archive and initialized its local account. The owner heard a Motorola reply with USB disconnected. Saved the [phase handoff](phases/PHASE_PHONE_12.md).

## 2026-11-28 — Phone-first phase 13 — Per-turn Android voice timing

Fixed reopening an installed voice profile and added persistent per-turn timing. The owner heard both test replies. The two records survived USB reconnect. [Phase handoff](phases/PHASE_PHONE_13.md)

## 2026-11-28 — Phone-first phase 14 — Shorter playback buffer

Compared three buffers on the Motorola and selected 500 ms. The owner approved the clear live reply and voice feel. Recorded [phase results](phases/PHASE_PHONE_14.md).

## 2026-11-28 — Phone-first phase 15 — Sentence overlap experiment

Rejected the tested overlap after the warmed matched fixture added a long segment gap and provided no onset gain. Restored the production source and Phase 14 APK. [Phase handoff](phases/PHASE_PHONE_15.md)

## 2026-11-28 — Phone-first phase 16 — Daily-use voice recovery

Added Restart voice, startup retry recovery and microphone permission feedback. The Motorola retained all ten chat messages through button restart and force-stop/reopen. Saved the [phase handoff](phases/PHASE_PHONE_16.md).

## 2026-11-29 — Phone-first phase 17 — Conversation and memory review

Added Conversation and Memory buttons to the Android debug voice screen. Both views matched the phone's account API data during device verification. All ten messages were preserved. Saved the [phase handoff](phases/PHASE_PHONE_17.md).

## 2026-11-29 — Phone-first phase 18 — Permission and interruption recovery

Verified denial and two capture interruptions on the Motorola. Fixed denial feedback being overwritten after startup. Existing history stayed identical and microphone permission was restored. [Phase handoff](phases/PHASE_PHONE_18.md)

## 2026-11-29 — Backend phase 19

Returned to backend-first scope at owner direction. Implemented authenticated revision-checked core-memory correction/clearing, atomic saves, stale persona/compaction protection, and startup preservation. Tested fresh-process persistence and account isolation. 83 tests passed, one optional live-model test skipped, exit 0. No app or device changes. Next: durable pending-memory queue. See docs/phases/PHASE_BACKEND_19.md.

## 2026-11-29 — Backend phase 20

Added account-local SQLite pending memory work, restart recovery, transactional claims, success acknowledgments, retained failed entries and explicit count/retry APIs. Logout stops future retries. 90 tests passed, one known baseline static storage-wrapper assertion deselected; separate user-isolation regression passed with legacy warnings. No app changes or live model claims. Next: downstream persona failure/concurrent-state reset repair. See docs/phases/PHASE_BACKEND_20.md.

## 2026-11-29 — Backend phase 21

Preserved accumulated persona work on model failure, added persisted retry backoff, consumed only the successful worker snapshot and prevented duplicate per-account workers. Added account-scoped persona processing status. Final isolated backend compatibility run: 138 passed, 1 optional live-model skip, exit 0. App/voice/installed APK unchanged. Local phase records are current. Push reached GitHub after network retry but failed because HTTPS authentication is unavailable; upstream untouched. Next backend work is independent phone/laptop memory synchronization qualification.

## 2026-11-29 — Backend phases 22–24

Built causal core-memory replicas, durable apply recovery, explicit peer approval/revocation, retained deletion records and reviewed conflicts. Added authenticated loopback APIs and private owner CLI. Final combined tests: 179 passed, 1 optional live-model skip, exit 0. Real two-process HTTP qualification passed with independent disposable accounts, duplicate import, offline edits/conflicts, process restarts and stale deletion replay. No production data, APK, app layout or voice changes. Phase documents 22, 23 and 24 plus MEMORY_SYNC.md and sanitized qualification evidence saved. Core-only scope; archive/notes/journal adapters remain next.

### Backend 22–24 publication attempt

Implementation committed as 5003c68. Authorized origin-only push reached GitHub and exited 128 because HTTPS authentication is unavailable (terminal prompts disabled). No force push or upstream activity. Recorded this result without credentials.

## 2026-11-29 — Backend phase 25

Implemented typed note/archive/journal adapters, shared replica identity/peer approvals, causal tombstones/conflicts, four-record snapshot paging, private CLI packages and recovery of paired files/index rebuilds before ordinary memory consumers. Existing storage readers and note revisions preserved. Final disposable regression: 200 passed, 1 optional live-model skip, exit 0. Both dataset and core HTTP qualifiers passed with independent synthetic accounts/processes. Initial wrong journal test filename was corrected before passing runs. No production data, installed app or voice changes. See docs/phases/PHASE_BACKEND_25.md and sanitized verification reports. Next: paired-device backend transport; publication still pending HTTPS authentication.

### Backend phase 25 publication

Committed implementation as b1334ab. Origin-only push exited 128: unavailable HTTPS authentication, terminal prompts disabled. No upstream activity or force push. Source tree was clean at the implementation checkpoint.

## 2026-11-29 — Backend phase 26

Added explicit device/replica/dataset grants, owner binding CLI, private TLS status/pull/push endpoints and one-shot bidirectional sync client. Verified TLS CA/hostname checks, identity binding, permission/revocation, offline replica work/retry and explicit conflicts. Selected regression: 231 passed, 1 optional live-model skip. Final real TLS/CLI qualification exited 0 using disposable loopback processes only. Fixed pairing manager standalone import path; focused 6/6 CLI tests passed. Phase/evidence records saved. No production listener, app, voice or hardware changes. Next: enrollment/profile preparation and reconnect controls; publication pending HTTPS authentication.

### Backend phase 26 publication

Committed implementation as 8758fbc. Origin-only push exited 128 because HTTPS authentication is unavailable. No force push or upstream activity. Working source was clean at the implementation checkpoint.

## 2026-11-30 — Backend phase 27

Added bound one-use invitations, atomic scoped redemption, transport-only enrollment credentials, public CA fingerprint helper and private profile creation/resume CLI. Verified preserved credentials, no legacy-route scope bypass, no early memory transfer and no repeated redemption on resume. Selected isolated tests: 251 passed, 1 optional skip, exit 0. Real disposable TLS qualifier passed, including fresh-process recovery after simulated verification failure and subsequent four-dataset sync. No production data, phone, app or voice changes. Phase/evidence records saved; next is bounded reconnect control/status. Publication pending HTTPS authentication.

### Backend phase 27 publication

Implementation committed as 4a57d6e. Authorized origin-only push exited 128 because HTTPS authentication is unavailable. No force push or upstream activity. Source tree was clean at the implementation checkpoint.

## 2026-11-30 — Backend phase 28

Implemented bounded explicit foreground reconnect attempts, private atomic status snapshots, read-only status, per-profile overlap prevention and Ctrl+C cancellation. Temporary peer failures retry; TLS/authentication/identity/protocol failures stop. Verified accepted-write/lost-response retry without duplicate notes and grant revocation between attempts. Selected isolated regression: 284 passed, 1 optional skip; final targeted refinement tests: 74 passed. Real TLS/process qualifier passed offline exhaustion, restart/retry, conflict review and immediate revoked-access stop. One new test initially expected HTTP 200 for device deletion; corrected to the existing 204 contract, then reran successfully. Preserved all earlier tests/history. No phone, UI, voice, production data or autostart changes. Exact commands and limits in phase/evidence records.

### Backend phase 28 publication

Implementation checkpoint 4871822 committed locally. Authorized normal origin/main push exited 128 because GitHub HTTPS authentication is unavailable. No upstream activity, force push or exposed-token use. Phase 28 complete locally; publication pending.

## 2026-11-30 — Backend phase 29

Implemented persistent account-local reminders, explicit IANA/DST handling, revision-checked CRUD, deterministic chat commands, agent tool integration and optional unfinished-commitment links. Added consumer-bound delivery leases, stable IDs, restart recovery and idempotent acknowledgements. Selected regression: 115 passed, 1 optional skip, exit 0. Real disposable HTTP child processes verified natural relative-date creation, restart before due delivery, reclaim after process loss, stale-ack rejection, matching ack retry and no terminal repeat. An initial new test assumed a nonexistent POST commitment-complete route; corrected it to the existing PUT/action=complete contract without modifying commitment behavior. No installed app, voice, production account, external inference or background alarm changes. Phase/evidence/owner-contract Markdown saved; native notification delivery remains pending.

Phase 29 final routing refinement: ordinary memory-recall questions remain normal chat. Final reminder API suite rerun: 15 passed, exit 0; evidence in docs/verification/backend_29/final_chat_results.txt.

### Phase 29 publication result

Implementation checkpoint 2fd03ee is committed locally. GIT_TERMINAL_PROMPT=0 git push origin main exited 128 because GitHub HTTPS authentication is unavailable with terminal prompts disabled. No successful publication or matching remote hash claimed. Upstream untouched; no exposed conversation token used.

## 2026-11-30 — Publication recovery and backend phase 30

Authenticated origin push first detected remote-only README deletion 1161191. Fetched and merged without conflict as 1b5d587; published all 50 prior local commits plus merge and verified matching live remote/local hashes. No upstream action or force push. Implemented native local reminder consumption in the existing user-enabled Android connection service, private per-profile receipts, permission gating, stable notification tags and logout/account-change shutdown. Notification permission is independent of screen observation. Selected isolated regression: 67 passed; direct JUnit delivery tests 8/8 passed; actual Android 35 adapter compilation passed. Restored missing generated Capacitor build inputs using exact lockfile dependencies, with tracked generated files unchanged. The installed phone app/approved voice was not replaced; physical notification verification remains pending.

### Phase 30 final verification boundary

Native consumer implementation is complete; full integration status is **implemented awaiting verification**. The bounded app Java build exited 124; one offline cached retry exited 1 due to uncached existing push-plugin Firebase/Kotlin dependencies. Focused source/API tests (67), Java policy tests (8) and final actual Android SDK adapter compilation passed. No APK installation, physical notification success or force-stop/reboot delivery claim. Canonical outcome: docs/verification/backend_30/android_build_results.txt. Next action remains final build/device verification for this implementation; no Phase 31 started.

### Phase 30 publication checkpoint

Implementation checkpoint e3f4f2bf7b18ef2cc791cf37f3c453b5291dc885 was pushed successfully to origin/main and matched live remote HEAD. Prior pending history is published. Native implementation remains awaiting complete APK/device verification for the documented dependency-resolution reason. The Java test evidence retained an extra blank EOF line at initial checkpoint; normalized that whitespace only, with raw output preserved outside Git, then reran whitespace/history checks. No test results or historical log entries removed.

## 2026-11-30 — Phase 30 completion on Motorola

Resolved the remaining declared Maven dependency with normal online resolution. Full Java compilation and all 12 Android unit tests passed. Reused the existing isolated Python 3.12.16 toolchain to build the standard-package APK and an instrumentation APK; the cold assembly timed out at native merging, and cached completion built both successfully. Added a fresh-package/explicit-marker qualification harness that refuses existing apps or an occupied backend port. Forty focused backend/harness tests passed.

After owner readiness, the initial device case found IllegalAccessError in instrumentation access to an app-internal class. Temporary packages were removed. Fixed test-side classloader access via reflection, rebuilt only the test APK and reran. Both device cases passed: denied permission retained scheduled work; permission grant delivered an actual background notification and acknowledgement; cancellation suppressed delivery; app process changed across restart; receipt and delivered revision persisted without another notification. Temporary packages removed, approved voice APK hash unchanged, no private voice data accessed or ADB forwarding created. Saved sanitized evidence and left app design/voice settings unchanged.

### Phase 30 completed-verification publication

Checkpoint 13c8eb4b91da37febb7481b234d1e2b5fb7116e8 was committed and pushed successfully to origin/main. Live remote HEAD matched local HEAD. The Motorola qualification, safety harness, test-side classloader fix and sanitized evidence are published. Upstream untouched; no force push or persisted Git credential.

## 2026-12-01 — Backend phase 31

Added owner-approved notes.checklist skills, explicit note side-effect previews and CLI support. Attached SQLite transaction commits note and invocation record together; exact approval/control rechecked under lock. Stable UUID retry preserves edits and never recreates deleted notes. Selected regression: 58 passed; real disposable HTTP/CLI restart qualification passed. No production data, phone, app design or voice changes. Next is explicit owner chat invocation, with no conversational auto-approval.

## 2026-12-01 — Backend phase 32

Phase 31 checkpoint 9c81594 was pushed and verified against live origin/main. Added explicit owner skill chat with shared execution/preview helpers. No approval command or authority expansion. Verified 68 tests and real HTTP chat across process restart, actual note persistence, pending/disabled denial, no duplicates and no model/history use. Next: bounded agent discovery/proposal tools only. No app design or voice changes.

## 2026-12-01 — Backend phase 33

Phase 32 checkpoint b091973ee83d1329c16a90b2f720c54a01a8a9d2 was pushed and matched live origin/main. Added registered bounded inspection/proposal tools. New/changed versions stay pending; duplicate versions preserve approval and disabled controls. Captured server-verified local owner authority after chat persistence, propagated only verified same-account batches into worker context and cleared authority on context restoration. No credentials enter internal message metadata. Verified 80 tests with one optional live-model skip and real disposable HTTP/background-worker/restart qualification. No production data, phone, voice or app design changes. This completes backend phases 31–33; owner review/use is the next meaningful boundary.

### Backend phases 31–33 publication checkpoint

Implementation checkpoints 9c81594bec592bd3fc38be1effe6a31ec5a1ef2f (note-writing skills), b091973ee83d1329c16a90b2f720c54a01a8a9d2 (explicit owner chat) and 23afe9c4ff55fd9f5b1f7d958fbf1771592fc93a (agent discovery/proposals) were pushed successfully to origin/main, each with matching live remote/local hashes. Relevant regression runs passed 58, 68 and 80 tests respectively; the last run skipped one optional live-model test. Three real disposable HTTP qualifiers passed. Historical logs preserved, secrets scanner clean, upstream untouched and no force push. Phase records and canonical evidence are in docs/phases/PHASE_BACKEND_31.md through PHASE_BACKEND_33.md and docs/verification/backend_31 through backend_33. No claim of autonomous code learning, live model tool-selection quality or combined final app completion.

## 2026-12-01 — Backend phase 34 findings

Started temporary installed Ollama on numeric loopback with cloud disabled and existing qwen2.5:1.5b-instruct weights. Added a disposable real-system-prompt/agent-loop qualification exposing only inspect_skills/propose_skill, with persisted-effect assertions rather than prose success. The live baseline exposed Ollama input truncation: 4,442 input tokens reduced to 2,050. This does not establish correct whole-agent skill selection. Qualifier assertion regressions and existing skill/permission/chat tests passed; canonical results and final live outcome are recorded in docs/verification/backend_34. Next is a compact explicit skill-drafting path; final app design and approved voice unchanged.

Phase 34 final outcome: 30 selected tests passed; real first-case baseline timed out at 240 seconds, exit 124, with no verified proposal. Recorded honest failure summary and removed only that run's synthetic temporary account directory. No live model success claimed.

## 2026-12-02 — Backend phase 35

Phase 34 checkpoint a280c1f70ce53a908f92d42e6e00f62b2bba0edc was pushed and matched live origin/main. Implemented explicit /skill draft CAPABILITY plus a short natural-language request through the existing owner-authenticated chat adapter. It uses only the local configured model with a compact prompt, capability-specific JSON schema, strict application validation, bounded input/output and no tools. Rechecks owner authority after inference; verifies actual cached client destination is loopback to prevent a concurrent configuration switch from sending request text remotely. Generated versions remain pending; duplicate approved/disabled versions retain owner decisions.

Initial live note/unsupported cases passed; text-only malformed output was rejected with 502 and no proposal. Retained the initial evidence. Added capability-specific constrained generation rather than relaxing validation. The corrected three-case real model/authenticated-route run passed: note 23.01s, text 18.02s, unsupported 9.61s. Selected regression: 88 passed. These are occasional skill-drafting measurements on the laptop, not live voice timings or full-agent qualification. App design, phone installation and approved voice unchanged.

Phase 35 final targeted real-model text case passed in 18.79s (exit 0), confirming the previous failure against the final actual-client destination guard. Secret scanner clean; append-only history and whitespace checks passed.

### Backend phases 34–35 publication and cleanup — 2026-12-02

Phase 34 qualification/findings checkpoint a280c1f70ce53a908f92d42e6e00f62b2bba0edc and Phase 35 implementation checkpoint c9095c88e73e06eb638d2c2a578eb479a45c78e9 were pushed successfully to origin/main with matching live local/remote hashes. The full-prompt failure remains documented; the compact local-model path passed all three real cases and the final targeted text case. 88 selected regressions passed; secret/whitespace/history checks clean. Temporary local Ollama was shut down, restoring its initial stopped state. Approved phone voice, app design and production data untouched. No upstream changes, force push or stored Git credential.

## 2026-12-02 — Backend phase 36

Audited existing phone drafts: legacy in-memory pairing drafts require a laptop and paired phone, so retained them unchanged. Added an independent account-private phone-local SQLite lifecycle, exact international number/message preview with payload digest, stable request UUID retries, explicit owner confirmation, cancellation, ten-minute expiry and one-time descriptor release. Release is not proof an Android UI opened or a call/text was sent; a lost release response cannot replay a descriptor. Added direct local chat and a prepare-only agent tool with verified-owner authority. 71 selected tests and separate-process real HTTP restart qualification passed. Next phase connects native owner review/handoff; approved voice and final design unchanged.

## 2026-12-02 — Phase 37 implementation in progress

Phase 36 checkpoint aa8d30cc8c0f6271ab140cfac06fa48afe3c82a7 was pushed and matched live origin/main. Implemented native phone-local request notifications, exact review, fixed dialer/composer intents and account/expiry/one-time-release checks. Initial Java compile and 15 unit tests passed; selected backend/harness suite passed 79 tests. APK/instrumentation build ongoing; physical test will use fresh packages and intercept all external communication intents. No device installation or sent communication is claimed yet.

## 2026-12-02 — Phase 37 physical qualification completed

The owner answered Ready now. Frozen offline-built APKs passed the fresh-package/port/voice-preservation checks. Both actual Motorola instrumentation cases passed: review/cancel/intercepted handoffs and process-restart persistence. Verified generic actual notification, exact private native review of synthetic number/Unicode SMS, denied-permission retention, backend cancellation, stale-notice refusal, profile-switch invalidation, correct dial/SMS intents intercepted before external-app launch and released-state persistence without repost. No call/text was sent. Harness removed both temporary apps, verified the approved voice APK unchanged and never read its private data. Final combined app/voice packaging and final design remain deferred. Canonical evidence: docs/verification/backend_37. This completes native phase 37; next useful phone task work is opt-in contact/name resolution rather than more voice tuning.

### Backend/native phases 36–37 publication — 2026-12-02

Phase 36 checkpoint aa8d30cc8c0f6271ab140cfac06fa48afe3c82a7 and phase 37 checkpoint 2c701f205fa5c8e4ddaeacf845c4cac9312f19f7 were pushed to origin/main, each with matching live local/remote hashes. Verified 71 then 79 selected Python tests, 15 Android unit tests, complete offline APK/instrumentation builds and two successful Motorola instrumentation cases. External phone intents were intercepted; no real call/text or external app rendering was tested. Both disposable packages were removed; final read-only package check showed only the separate approved voice app. Its APK fingerprint was unchanged and private data was not accessed. Final daily-use app/voice integration and app design remain deferred. Upstream untouched; no force push or persistent Git credential. Phase records and exact next action are saved for continuation.

## 2026-12-02 — Backend phase 38

Added an account-private owner-selected contact directory, not an Android address-book reader. Imports/edits/deletions require explicit owner confirmation; stable UUID retries preserve later edits and tombstones. Exact Unicode-normalized name/alias lookup returns bounded candidates with masked number hints. The agent can prepare only a single exact current match; ambiguous or null-query bypass attempts fail closed. Owners can explicitly choose a candidate through the owner API. Full target number fields are omitted from contact-mode tool receipts.

Phone previews now include an immutable recipient label covered by their review digest. Existing SQLite phone stores migrate with empty labels and unchanged legacy digests; contact changes never retarget existing previews. Verified 106 selected tests, real HTTP/process restart qualification and isolated Python 3.12 lookup/labelled-draft/release smoke. No real contacts, Android provider, device UI, model inference or communication accessed. Next is native selected-contact import/name-aware review; final design and approved voice untouched.

### Backend phase 38 publication — 2026-12-02

Implementation checkpoint ed63b4a1e2801816da852733412dde1b2f569484 was pushed successfully to origin/main and matched live local/remote HEAD. 106 selected tests, real disposable HTTP/process restart qualification and Python 3.12.16 smoke passed. No actual contacts, Android provider, phone UI, model inference or communication was accessed. Native selection/import and recipient-name rendering remain phase 39; approved voice and final app design unchanged. Secret/whitespace/history checks clean; upstream untouched and no force push or persisted Git credential.

## 2026-12-02 — Phase 39 resumed after review-system interruption

Recovered saved native selected-contact code and tests. Initial Java build had passed (1m 45s), and initial backend/frontend tests passed 67 cases. The prior full APK command was rejected before execution because automatic approval review could not run at a usage limit; subsequent batched harness edits were therefore not executed. Owner requested continuation, and the same APK build was accepted on retry. Completed the synthetic-device harness and resumed verification. No real contacts, test installation or communication is claimed yet.

### Phase 39 first device attempt and corrections

After owner readiness, the first physical case stopped on the Activity-window protection assertion before Save; test apps were removed. Secured the actual contact/phone dialog windows explicitly, and moved the assertion to the sensitive dialog windows. Code inspection also caught contact creation returning HTTP 201 while the new shared client only accepted 200; added endpoint-specific 201 handling and a protocol regression test. The failed attempt is preserved separately; corrected APK/unit rebuild is underway. No real contacts or communication accessed.

### Phase 39 corrected build and physical retry

Corrected offline APK/instrumentation build passed in 2m 12s; all 21 Android unit tests passed, including endpoint-specific HTTP 201 acceptance. The synthetic provider now also tests multirow refusal. Production APK has no READ_CONTACTS/WRITE_CONTACTS/CALL_PHONE/SEND_SMS permission and no test provider. Frozen corrected artifacts are in recovery/backend_39/artifacts_fixed. Owner's Ready now test window remains active; announced and started the corrected physical retry with picker/dialer intercepted. Final device result is pending.

## 2026-12-02 — Phase 39 functional qualification completed

Selected-contact consent/import and name-aware phone review passed two real Motorola functional instrumentation cases using only a synthetic test provider and intercepted picker/dialer. Verified cancelled/invalid/denied/multirow refusal, account change before row access, explicit-only save, named exact-number review, durable restart and no repeat of released requests. Earlier selected suite: 97 passed; final selected regression: 74 passed; Android units: 21 passed. Offline corrected production build passed; final instrumentation-only build passed in 2m 4s. Test apps removed; approved voice APK unchanged; no real contacts, outgoing communication or voice private-data access.

The optional secure-window assertion failed on four preceding attempts and on the retained strict diagnostic. The phone did not retain the requested flag even in direct probes. Kept production flag requests, separated this extra diagnostic from required functional checks and explicitly recorded secure_window_diagnostic_passed:false. No screenshot protection is claimed and no phone settings were changed. Full evidence: docs/verification/backend_39/EVIDENCE.md. Publication pending reviewed checkpoint.

## 2026-12-02 — Phase 39 publication and phase 40 named drafts

Phase 39 checkpoint d0172baebe1d7be9e28222b1454cdeeb0b709fc3 pushed to origin/main and verified matching live remote. Upstream untouched. Its optional secure-window diagnostic remains explicitly failed; functional contact qualification passed.

Continued owner-authorized useful backend integration: exact saved-contact lookup and named call/SMS draft commands bypass the model while retaining direct local-owner authority and required native review. Single current exact match only; partial/ambiguous/missing/deleted/stale names refused. SMS payload whitespace preserved; UUID retries never retarget. 70 selected API/store tests passed, plus real disposable HTTP/process restart qualification. No Android packaging/device run or real contact/call/text access in phase 40. Approved voice and final design unchanged. Phase doc/evidence: docs/phases/PHASE_BACKEND_40.md and docs/verification/backend_40. Publication pending.

## 2026-12-02 — Verified phase 40 publication

Checkpoint 638a0c818972df03388b56f2a418441c8b91b8be pushed successfully to origin/main; live remote matched local HEAD. Phase 39 checkpoint d0172baebe1d7be9e28222b1454cdeeb0b709fc3 is included. 70 phase 40 tests and real disposable HTTP/restart qualification passed; no real contacts or communication, no new Android deployment and no approved voice changes. Secret scanner, whitespace and append-only history checks passed. Origin only, no force push, no upstream activity, Git credential held only in the temporary publisher process. Next substantial implementation is native encrypted memory-sync enrollment and explicit foreground reconnect; final app design/combined daily-use packaging remain deferred. Phase 39 screenshot protection remains unverified.

## 2026-12-02 — Phase 41 encrypted native adapter implementation

Owner requested the next phase. Baseline ef260c2. Added account-specific Keystore/no-backup state using the existing encrypted store with backward-compatible defaults, restricted local-owner memory requests, in-memory CA enrollment and pending-state resume, and explicit one-shot sync/forget operations. No WebView exposure, service, UI redesign or approved voice changes. Initial 45 then 99 selected tests passed; initial Android build passed in 2m 10s. Real TLS qualifier passed after correcting its test-only device-list identifier (first attempt ended after transfer but before revocation assertion; no success claim retained from that failed run). Final units/APKs and synthetic Keystore device checks are running. No full native enrollment/device memory transfer claimed yet.

## 2026-12-02 — Phase 41 verified encrypted adapter/storage milestone

100 selected Python tests, 23 Android unit tests and the real disposable TLS protocol qualifier passed. Final offline APK repackage passed in 2m 21s after including the removed-local-trust check. Three actual Motorola instrumentation cases passed: encrypted no-backup store with non-exportable Keystore key, absence of synthetic plaintext and tamper/cross-account-key refusal; process-restart recovery; and packaged Python import with real Java callbacks/JSON summary conversion. No foreground Activity, real memory transfer, approved voice private-data access or new listener/service. Test apps removed; approved voice APK unchanged. Build hashes match physical evidence.

Scope distinction: TLS protocol was qualified with a memory-backed bridge on the laptop; Android encryption and callback packaging were qualified on the phone. This does not establish full on-device PhoneMemorySync enrollment/synchronization. That is phase 42. Forgetting a local encrypted profile explicitly does not revoke the remote credential or remove replica trust. Lost redemption response before encrypted state save still requires owner-side credential/invitation review. Mid-transfer interruption retains accepted changes; there is no whole-account rollback guarantee. Canonical evidence: docs/verification/backend_41. Publication pending.

## 2026-12-02 — Phase 41 publication confirmed

Implementation checkpoint ffac41a83e59232bf54947b92f7126ed9b29cc1c pushed successfully to origin/main and matched live remote. 100 Python tests, 23 Android unit tests, final-source real disposable TLS qualification and three actual Motorola encrypted-store/restart/Python-callback cases passed. Tested APK hashes match the recorded build. Full native enrollment/sync on the phone remains phase 42, not an accomplished phase 41 claim. Temporary test apps removed and approved voice unchanged. Secret, whitespace and append-only history checks passed; no deletions, force push or upstream activity. Git credential used only by the temporary in-memory publisher.

## 2026-12-02 — Phase 42 full native qualification prepared

Owner requested continuous progress until an important need. Baseline 5bf4c9. Added a synthetic native instrumentation suite that starts the embedded backend without an Activity, invokes the actual PhoneMemorySync adapter and checks fingerprint refusal, four datasets/read-back, account/token/UI-thread/subset refusal, encrypted resume after force-stop, explicit reconnect, remote revocation, removed trust and local-only forget. Host harness uses a disposable loopback TLS peer and a uniquely allocated --no-rebind ADB reverse mapping; preserves existing mappings/apps/approved voice and cleans its own resources. 50 focused tests passed. Offline APK build ongoing; no full native device pass claimed yet.

## 2026-12-02 — Phase 42 full native synchronization verified

50 focused tests and four actual Motorola native instrumentation cases passed using the real PhoneMemorySync adapter, embedded full-owner backend, Keystore profile and Python pinned TLS together. Verified independent replica, fingerprint refusal, all four datasets with archive/journal read-back, account/token/UI-thread/subset refusal, encrypted restart resume, explicit reconnect/new note, server revocation, removed trust and local-only profile forget. Laptop independently verified phone core content and 7 then 8 merged notes; only one scoped server device persisted across resume. Offline build passed in 2m 9s; production APK byte-identical to phase 41. No production source fix needed.

Used only synthetic disposable accounts and a uniquely allocated --no-rebind ADB reverse mapping. Tunnel removed, earlier mappings preserved, both test APKs removed, approved voice APK unchanged and private data untouched. No foreground Activity or real memory. This proves USB-assisted native interoperability, not direct Wi-Fi. Evidence: docs/verification/backend_42; next phase 43 checks private-LAN reachability/transport. Publication pending.

## 2026-12-02 — Phase 42 publication and direct-Wi-Fi retry

Phase 42 checkpoint 93537e147ef200d20c32db67277b60d2fb14fefe pushed to origin/main and live remote matched. Continued phase 43: both devices have private Wi-Fi addresses on the same subnet; disposable TLS harness now accepts a specific RFC1918 bind, generates matching SAN certificate and validates the phone source in transfer logs. No wildcard/public listener or USB tunnel in LAN mode. 48 selected tests passed; reused phase 42 APKs without production changes.

The first LAN attempt lost USB after replica initialization and before fixture/enrollment; disposable laptop server stopped, but disconnected ADB prevented test-package cleanup. Asked owner to reconnect; owner answered Connected. Verified the leftover app/test APK hashes and test-only marker, removed only those known packages and confirmed cleanup. Retrying with unchanged private Wi-Fi addresses. No LAN success, real memory transfer or final app/voice change claimed yet.

## 2026-12-02 — Phase 43 network diagnosis and approved manual firewall step

Direct-Wi-Fi retry reached the real native enrollment but timed out in TCP connect before TLS handshake; test server and apps were removed. Routes on both devices select Wi-Fi. A short credential-free private listener works locally but is unreachable from the phone. UFW is enabled with default input DROP, making it a likely blocker; no TLS validation was weakened. Added a validated explicit LAN test-port option so the approved rule can be limited to TCP 19443 rather than opening a range. 52 selected tests passed.

Owner explicitly approved temporarily allowing only the Motorola's private address to the laptop's private address on wlan0/TCP 19443, overriding CLAUDE.md's no-sudo rule for this action. sudo -n ufw status could not gain root because the execution environment enforces no_new_privileges; this was an OS constraint, not an automatic approval rejection. No firewall changes executed by the agent. Gave the precise narrow UFW command for the owner to run in their terminal and requested Done. Matching manual rule deletion will be required after the test; do not claim automatic cleanup. No direct-Wi-Fi success yet.

## 2026-12-02 — Phase 43 direct-Wi-Fi qualification completed

Owner ran the approved phone-specific wlan0/TCP 19443 allow rule. Full native qualification then passed all four device cases over private Wi-Fi; TLS peer observed the expected phone source address. Four datasets/read-back, encrypted restart/reconnect and account/token/UI-thread/subset/revocation/trust refusal passed. Reused phase 42 APKs; 52 selected tests passed. No USB tunnel, production code or real memory. Test apps/listener removed and approved voice unchanged. Owner reported removing the exact temporary rule; a credential-free post-removal probe works locally but is blocked from the phone again. Privileged firewall audit unavailable; no agent sudo/root change or bypass occurred.

Evidence: docs/verification/backend_43/motorola_wifi_sync.json, firewall_cleanup.json and attempts.json. USB remained attached for instrumentation control; no physically unplugged claim. Next useful milestone is functional native owner consent/connection controls; final visual design and approved voice stay unchanged. Publication pending.

## 2026-12-02 — Owner priority override: standalone phone first

Owner explicitly deferred Wi-Fi connection, multi-device and desktop until the phone-only companion is ready. Preserved unfinished phase 44 source/records on deferred/memory-sync-controls at 0707de4, with physical UI verification clearly incomplete. Returned active main to the phase 43 baseline so unfinished sync controls are excluded. No completed source/data was deleted and no installed app or voice configuration changed.

Updated project brief/current status/roadmap. Next identified useful milestone is Phase 45 phone-only saved-memory correction: the phone view is read-only while the revision-checked backend already exists. Start from that foundation rather than repeat voice or sync tests. Final visual design remains deferred. The old sync cable/foreground question is no longer required. This checkpoint changes project direction/documentation, not runtime behavior.

## 2026-12-03 — Phase 45 phone-only memory correction implementation

Owner said the phone is connected and asked for continuous progress. Baseline 1d7cfaf. Added CoreMemoryEditor/CoreMemoryEdit and a fixed core-memory extension to the existing account-bound local client. Exact text/revision saves, conflict/error draft retention, explicit latest-version review, empty-save/per-block-clear confirmation and account/lifecycle invalidation. Existing phone Memory button delegates to the editor; conversation rendering and approved voice runtime/settings unchanged. Explicit Proxy.NO_PROXY keeps owner requests on local transport.

32 backend tests, 6 safety/detached-control tests and 26 Android units passed. First cached full APK build passed in 2m 7s. Physical qualifier uses fresh app/test packages, a marker-guarded debug host, synthetic account/history/archive and a separate dummy loopback error fixture. Detached bounded instrumentation avoids coupling test completion to a briefly resetting USB shell; no Wi-Fi/ADB tunnel or peer server. Test running; no device pass or installed daily-app update claimed yet.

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

## 2026-12-04 — Phase 53 implementation session

Baseline f516ac20a0962ba3a9c450f790b071de7baf69ee was independently confirmed published to origin/main. Added optional foreground wake runtime, lifecycle controls, hashed public-model extraction, production-decoder synthetic instrumentation and strict supplemental-native updater review. Existing approved speaking/recognition binaries and protocol unchanged. Initial sandboxed Gradle invocation could not write its existing wrapper lock; reran with authorized host access. Build/physical qualification in progress, no daily change or real audio recorded. Preflight pytest: 12 passed (exit 0).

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

## 2026-12-07 — Phase 62 real phone qualification passed

After the Motorola ROM change, the disposable coding APK and matching test APK were rebuilt and installed temporarily. The approved public Qwen weights were transferred with checksum verification. The real phone run passed generated-code execution, automatic repair after an injected faulty candidate, retained regressions, failed-upgrade protection, tested rollback to the previous active version, natural coding-job planning/execution and deduplication, isolated JavaScript globals and runaway-code recovery, and persistence across an actual process restart. The disposable packages and staged model were removed. Evidence: docs/verification/backend_62/device_coding.json and ready_device_logs13 outside Git. The daily Sora package was absent after the ROM change, so no daily app was installed or promoted; microphone, speaker, owner data, and approved voice assets were untouched. Host suite after harness fixes: 96 passed. Next is guarded daily-candidate build/promotion, not another tiny manual slice.

## 2026-12-07 — Restored last verified daily APK after ROM change

The last verified Phase 61 daily APK was restored as `com.miru.companion.phoneprobe`; source and installed SHA256 both equal `ce992ab209a5bcb4e89e0ab05ae24730bbf8535fc9ed612376ab188820db4fcb`. The Phase 62 coding APK remains a separate test artifact and was not installed as the daily app.

## 2026-12-07 — Phase 63 explicit self-improvement bridge

Added explicit owner admission for self-improvement. Deliberate requests route bounded learned capabilities to the tested coding/test/repair/version/rollback engine; ordinary inability replies do not trigger generation. Core/device/native/GitHub-install requests return `needs_staged_build` and never silently activate. Added owner-only API and spoken-command integration. Host verification: 58 focused tests passed. Trusted GitHub skill import and signed core-source changes remain future work.

## 2026-12-07 — Phase 64 trusted GitHub manifest import

Added a narrow owner-only import route for one validated JSON skill manifest from raw GitHub. The response is bounded to 32 KiB, validated against the existing declarative proposal schema, and saved as pending only. No downloaded content is executed, approved, installed, or used for native/core changes. Focused verification: 57 passed; network fetches mocked.

## 2026-12-07 — Phase 65 digest-pinned trusted sources

Required an explicit owner-supplied SHA-256 digest for GitHub manifest imports. Downloaded bytes are verified before JSON/schema acceptance; mismatches leave the proposal store unchanged. The verified digest is returned with source metadata. Focused verification: 38 passed.

## 2026-12-07 — Phase 66 trusted Ed25519 signatures

Added optional Ed25519 verification over exact downloaded manifest bytes. Signed imports require a preconfigured trusted public key; untrusted or invalid signatures are rejected. No automatic key enrollment or proposal approval was added. Focused verification: 40 passed.

## 2026-12-07 — Phase 67 phone-reviewable provenance

Persisted verified GitHub source metadata alongside imported proposals and exposed it through existing proposal reads/lists. Approval and execution remain explicit. Focused verification: 40 passed.

## 2026-12-07 — Phase 68 phone review bundle

Added a read-only owner-authenticated review endpoint returning imported proposal details, source provenance, control state, and safe next actions. The route changes no state; exact-digest approval and execution endpoints remain separate. Focused verification: 41 passed.

## 2026-12-07 — Phase 69 guarded promotion blocked

The connected Motorola accepted read-only identity checks. A phoneprobe candidate was rebuilt with all 32 approved native libraries, but the guarded updater stopped before backup/install because foreground-wake manifest/model assets were unavailable. No phone data or APK state changed.
## 2026-12-07 — Phase 70 phone-local Qwen provider

Added a bounded Android model import path for `qwen.gguf`, configured the existing local OpenAI-compatible phone endpoint for Chat and Memory, and exposed an Android-only API setup action. Added loopback/credential validation and focused host tests. A fresh phoneprobe APK compiled with approved native and wake assets; no phone installation or model import was performed in this host slice.
## 2026-12-07 — Phase 71 startup restoration diagnosis

Read-only phone checks found `qwen.gguf` present and the saved Chat/Memory config pointing at a stale random loopback port, while no local model process was running. Added Android startup restoration to restart the local Qwen server and rebind the provider after process restart. Voice-pack ZIP remains a separate, verified bundle requirement.
## 2026-12-07 — Phase 71 APK and voice pack prepared

Rebuilt the Phase 71 phoneprobe APK with the verified pinned Vosk/JNA/ONNX dependencies, all 32 arm64 libraries, foreground wake model, and Hey Sora assets. Recovered the full voice pack from the verified phone backup, checked all ten files against the packaged size/SHA-256 manifest, and copied it to `/sdcard/Download/Sora Voice Models.zip`. The phone app still requires the owner to import the ZIP in Voice Test before guarded APK promotion; no install or private app-data mutation has occurred.
