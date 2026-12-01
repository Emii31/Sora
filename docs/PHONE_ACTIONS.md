# Phone-local call and SMS requests

The local owner can prepare an exact-number call or SMS request without a laptop or pairing. Legacy paired-laptop drafts remain separate and compatible. Numbers must include + and country code (7–15 digits); no contact lookup or inferred number. SMS text is exact, up to 1,000 characters with newlines allowed.

POST /api/phone-drafts/local with exactly request_id (canonical UUID), kind (call/sms), number and message (empty for calls). Returns request, created and communication_sent:false. Reusing the UUID with the same payload returns the existing state; different content conflicts. GET the collection with offset, /pending for all active requests (max 50), or /UUID for the exact preview.

POST /UUID/confirm with revision, digest and confirm:true. POST /UUID/cancel with revision. POST /UUID/release with revision, digest and confirm:true only after confirmation. Release returns one descriptor {kind,number,message}; identical later release retries return released:false and descriptor:null. No descriptor is rearmed on backend restart. Released means released to a consumer, never proof of a call, text or even successful UI launch. If delivery/launch is lost, create and review a fresh UUID. This intentionally favors avoiding duplicate handoffs. Draft/confirmed requests expire after ten minutes; release/cancel/expiry cannot be undone.

All local API routes require direct-loopback full local-owner bearer authentication. Paired, guest, remote and query-token authority cannot use them. Responses are no-store. State stays in the account data directory and is included in existing clear-all/account removal semantics; it is not replicated or placed in chat history.

Explicit backend chat commands: /phone local list; /phone local read UUID; /phone local call UUID +NUMBER; /phone local sms UUID +NUMBER followed by a new line and exact message. These prepare previews only. The prepare_phone_action agent tool also prepares only and requires verified owner turn authority. It cannot confirm, release, guess contacts or send. Native review/handoff is a separate phase; final UI design and approved voice are unaffected.

## Native review adapter

The existing owner-enabled companion service has a phone-local pending-request consumer. When notification permission/channel are enabled, it posts a generic review notice without the number or message. Tapping opens a non-exported native review Activity and fetches the exact request from the local backend. Open dialer/Open SMS composer explicitly confirms/releases the reviewed payload. The external phone app still owns final Call/Send. Cancel request updates the backend; Back only closes review.

No automatic call/SMS permissions, contact access, external arbitrary intents, remote fallback or new service/autostart were added. Account/token/origin changes invalidate the client, expired/cancelled/released requests cannot be opened, and private request-ID receipts avoid repeated notices. A lost release/launch response requires a fresh reviewed request; no silent retry. This adapter does not change final app design or the approved voice prototype. Physical qualification is tracked separately under docs/verification/backend_37 and uses intercepted external intents, not real sent communication.
