# Using Sora's phone-local tasks

Open Sora and wait until Hold to talk is ready. Hold it while speaking, then release and wait for the reply.

Try these explicit phrases:

- “Save a note titled Shopping saying Buy green tea.”
- “Show my notes.”
- “Read my note titled Shopping.”
- “Set my reminder timezone to Asia Dhaka.”
- “Remind me tomorrow at 9 AM to drink water.”
- “Remind me in two minutes to drink tea.”

Notes stay on this phone. Long reads are announced as previews; the full note remains saved. If two notes share a title, Sora asks for a specific note instead of guessing. Voice note deletion is not part of these phrases. Memory opens your editable core portrait; it is separate from the notes list.

Set your timezone explicitly before creating reminders. Relative schedules have minute precision and round up to the next minute. Saving a schedule does not by itself enable background notifications. In the Phase 49 build, open Reminders → Enable background reminders. Allow notifications when Android asks, then tap Enable again. Allow Alarms & reminders in Android settings, return to Sora, and tap Enable again. A blocked notification channel must also be enabled through Notification settings. New delivery mode stays off until you choose Enable.

Reminders lists saved schedules and their states. Refresh reloads them; cancellation requires confirming the selected reminder and rejects a changed/finished revision. Pause background reminders stops the local reminder service without deleting schedules. After a pause, enabling can deliver reminders whose time has passed. Notification taps return to reminder review. Delivery uses this phone's own backend; USB, laptop and Wi-Fi are unnecessary for normal use.

Android force-stop pauses delivery until Sora is reopened. Reboot handling needs the first unlock; physical reboot and deep-idle delivery have not yet been verified. Permission denial and device battery restrictions can prevent/delay notifications. Do not rely on this development build for a time-critical alarm. The existing debug compatibility warning remains a final packaging issue; it does not require reinstalling models or changing the approved voice.

Only these bounded phrases and the existing explicit commands are supported here. A conversational mention or a negated request does not run a task. If a task result cannot be saved to conversation, inspect your saved tasks before repeating it; a task may already have succeeded. Owner phone save/read acceptance passed in Phase 48 repair. Some unclear speech still needs repeating; the app must not invent a completed task.

## Phone requests (Phase 50 build)

Open Phone requests → Add a selected contact. Choose one number entry yourself, review its name and exact international number (including +country code), optionally give it an easy English alias, then choose Save to Sora. Sora does not scan the address book. A local-format number must be corrected explicitly by you; Sora does not guess its country code.

Using the exact saved name or alias, say:

- “Prepare a call to my saved contact Friend.”
- “Prepare a text to my saved contact Friend saying I will be home soon.”
- “Show my phone requests.”

Open Phone requests to review the exact name/number/message. Cancel request discards that pending draft. Open dialer or Open SMS composer releases it once; you still choose Call or Send in Android. Voice only prepares drafts and cannot approve or send. Missing/ambiguous names fail without guessing. Do not repeat after a lost acknowledgement before inspecting pending requests: a draft may already exist. Drafts expire after ten minutes. New voice/native acceptance on the owner's chosen contact remains pending; automated qualification used synthetic contacts and intercepted handoffs only.
