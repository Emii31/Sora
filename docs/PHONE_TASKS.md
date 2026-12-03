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

Set your timezone explicitly before creating reminders. Relative schedules have minute precision and round up to the next minute. Saving a schedule does not by itself enable background notifications: daily-app notification delivery/controls are the next integration milestone. Do not rely on this development build for a time-critical alarm.

Only these bounded phrases and the existing explicit commands are supported here. A conversational mention or a negated request does not run a task. If a task result cannot be saved to conversation, inspect your saved tasks before repeating it; a task may already have succeeded. Owner phone save/read acceptance passed in Phase 48 repair. Some unclear speech still needs repeating; the app must not invent a completed task.
