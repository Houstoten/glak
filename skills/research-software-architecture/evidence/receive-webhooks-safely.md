# Accept webhooks from another company without losing, faking or repeating them

Accept HTTP callbacks from an outside provider, prove who sent them, save them before replying, and apply each one correctly even if it arrives late, twice or out of order.

## In short

**Usual way:** The usual way is to check the signature, put the work in the job queue that the application already has, reply quickly with 2xx, and ignore event ids that were already handled. We are fairly sure of this, because GitHub and Stripe both advise it. A separate inbox table with timed claims is less common. You need it when a lost event costs money and your queue can lose jobs.

**Simpler option:** Verify the signature, then do the work and insert the provider's event id under a unique constraint in one database transaction. Reply 2xx only after commit and let the provider retry failures. Never skip the signature check. If the work is slow, put it into the job queue you already have and reply 2xx when the queue has stored it. Keep the handled event ids so that a repeat changes nothing. This is what large providers ask of receivers.

**Too much when:** The callback only tells you to refresh data that you already fetch on a schedule. Volume is low, processing is one fast database transaction, and the provider retries reliably.

**Traps:**
- **Only a request proven to come from the provider can change data.** Anyone who finds the URL can mark an unpaid order as paid.
- **A 2xx reply means that the event is saved.** inbox. A crash after the reply loses the event, the provider does not resend it, and a paid order stays unpaid.
- **Receiving the same event again has no further effect.** A provider retry adds the credit or ships the order twice.
- **A late event cannot undo a newer result.** A delayed "processing" event turns a completed payout back into an unfinished one.

**Try first:** Send a valid-looking body with a wrong signature, then change one byte of a correctly signed body. Expect: Both get 4xx, and no inbox row or business change exists.

**Sources:**
- GitHub Docs, best practices for using webhooks: "you may want to set up a queue to process webhook payloads asynchronously" https://docs.github.com/en/webhooks/using-webhooks/best-practices-for-using-webhooks
- The developer who runs tasteck, a small subscription product for one industry in Japan, 2026: One customer had no matching row in the database, so the handler answered 400 to signed payment events. Stripe tried again and again, and 21 events failed over five days. A warning email said that Stripe would switch the endpoint off. The author added the missing row, sent the events again, and now logs such a case and answers 200. https://dev.to/edhiblemeer/stripe-webhook-was-silently-failing-for-5-days-the-4xx-retry-trap-and-the-beginning-of-month-time-5d2o
- getsentry/sentry: The request is saved first, processing is triggered, and only then is 202 returned. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/integrations/middleware/hybrid_cloud/parser.py#L221-L235
- medusajs/medusa: The route queues the raw body with a delay and retry limit, then replies 200. A queueing error gives 400. https://github.com/medusajs/medusa/blob/33ca9c417b79/packages/medusa/src/api/hooks/payment/%5Bprovider%5D/route.ts#L33-L59
- juspay/hyperswitch: An unverified callback is rejected if the provider requires verification. Otherwise it passes an optional rate limit before causing a provider call. https://github.com/juspay/hyperswitch/blob/c09b7a4d1c80/crates/router/src/core/webhooks/incoming.rs#L628-L654

## Fits when
- A provider such as a payment, source-control or messaging service calls your public endpoint.
- A callback changes important data, such as marking an order as paid.
- Processing can be slow or can fail, and the provider has a short timeout or limited retries.

## Too much when
- The callback only tells you to refresh data that you already fetch on a schedule.
- Volume is low, processing is one fast database transaction, and the provider retries reliably.

## Simpler option
Verify the signature, then do the work and insert the provider's event id under a unique constraint in one database transaction. Reply 2xx only after commit and let the provider retry failures. Never skip the signature check. If the work is slow, put it into the job queue you already have and reply 2xx when the queue has stored it. Keep the handled event ids so that a repeat changes nothing. This is what large providers ask of receivers.

## What most teams do
The usual way is to check the signature, put the work in the job queue that the application already has, reply quickly with 2xx, and ignore event ids that were already handled. We are fairly sure of this, because GitHub and Stripe both advise it. A separate inbox table with timed claims is less common. You need it when a lost event costs money and your queue can lose jobs.

**The examples below:** Medusa, which replies and then works from an event bus, is closest to the usual way. Sentry's stored requests between regions and Hyperswitch's many payment providers are special to their products.
- GitHub Docs, best practices for using webhooks (official docs): "you may want to set up a queue to process webhook payloads asynchronously" GitHub asks for a reply within 10 seconds and suggests an ordinary job queue for the work. https://docs.github.com/en/webhooks/using-webhooks/best-practices-for-using-webhooks
- Stripe documentation, webhooks (official docs): "You can guard against duplicated event receipts by logging the event IDs you’ve processed, and then not processing already-logged events." Stripe advises storing processed event ids, quick replies and a queue. https://docs.stripe.com/webhooks

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **The developer who runs tasteck, a small subscription product for one industry in Japan, 2026:** One customer had no matching row in the database, so the handler answered 400 to signed payment events. Stripe tried again and again, and 21 events failed over five days. A warning email said that Stripe would switch the endpoint off. The author added the missing row, sent the events again, and now logs such a case and answers 200. "Daily error count alerts won't catch month-aligned failures." **For you:** Set an alert for failures of each event type, because monthly events hide in normal logs. Before you answer 200 for an unknown record, save the event where somebody will look at it; a log line alone can lose a payment. https://dev.to/edhiblemeer/stripe-webhook-was-silently-failing-for-5-days-the-4xx-retry-trap-and-the-beginning-of-month-time-5d2o
- **A developer, about his earlier job at a telehealth company, 2026:** A supplier left out status events, so requests jumped from sent to closed or got stuck. There were only two or three a week, but each stuck one cost a support person about an hour, and patients sometimes waited over a week. The stored messages proved that the events had never arrived. "We stored every webhook payload we received in our own database." **For you:** Safe receiving does not help when the event is never sent. Check the status with the supplier on a schedule too, also at low volume. https://dev.to/tomert16/when-the-vendors-webhooks-skip-steps-1398
- **Dan Farrelly, former technical head of Buffer, a social media tool, 2022:** Buffer took in millions of events a day from social networks and Stripe. One customer with an outage or a prize game could multiply the volume. His advice from this time is to store or queue the message at once, reply, and do the work later at a speed that the database can carry. "inbound events for comments, DMs, at-replies would spike to 10-100x typical volume" **For you:** You need the queue for peaks that you do not control, not for the average. At low volume with short work, one database transaction is enough. The author sells something here: Inngest, his company, sells a service that receives webhooks and runs the work. https://www.inngest.com/blog/building-webhooks-that-scale

## Patterns in it
- [Webhook Signature Verification](patterns/webhook-signature-verification.md): Checks the signature over the exact raw body, compares it in constant time, and rejects old timestamps where the provider signs one.
- [Inbox](patterns/inbox.md) (optional): Saves the verified request, with its provider event id, before replying 2xx. Processing reads from this table. Needed when your queue can lose jobs. With a durable queue, keeping the handled event ids is enough.
- [Idempotent Operations](patterns/idempotent-operations.md): A unique constraint on provider and event id, plus business changes that are safe to repeat.
- [Task Queues](patterns/task-queues.md): Runs the work outside the HTTP request, so that the reply stays fast.
- [Heartbeat and Lease](patterns/heartbeat-lease.md) (optional): Claims a saved event for a limited time only, so another worker takes over if the first one dies. Needed only when you process from your own table. A job queue already does this.
- [Retry](patterns/retry.md): Retries temporary processing failures with backoff and a limit. Does not retry permanent rejections.
- [Finite State Machine](patterns/finite-state-machine.md): Rejects changes that would move an object backwards when events arrive out of order.
- [Pessimistic Locking](patterns/pessimistic-locking.md): Changes one payment or order at a time, and reads its status after taking the lock. A conditional update (optimistic-concurrency-control) is an equal substitute.
- [Distributed Lock](patterns/distributed-lock.md) (optional): Lets one worker at a time handle a payment or cart when the work covers more than one database transaction. The lock can expire, so the status check is still needed.
- [Dead Letter Queue](patterns/dead-letter-queue.md) (optional): Keeps events that ran out of retries, for inspection and replay.
- [Reconciliation](patterns/reconciliation.md) (optional): Asks the provider for the current status, to cover callbacks that never arrive or cannot be verified.
- [Rate Limiting](patterns/rate-limiting.md) (optional): Limits unverified or excessive callbacks before they cause expensive work.
- [At-Least-Once Delivery](patterns/at-least-once-delivery.md): The provider sends the callback again until it gets a 2xx reply, and the reply is sent only after the event is saved.
- [Webhooks](patterns/webhooks.md): The whole page is the receiving side: check the signature, store the event, answer fast and process once.

## Related pages
- [Take a payment or order and reliably tell other services](pay-and-notify.md)
- [Send webhooks to customers' servers reliably and safely](send-webhooks-reliably.md)
- [Run background jobs with retries](background-jobs-with-retries.md)
- [Import a large file from a user in the background and report the bad rows](import-a-large-file-from-a-user.md)

## How it fits together
Our summary, not evidence.
1. Read the raw body with a size limit. Do not parse and re-encode it before the signature check.
2. Verify the signature with the secret for that provider or account. Reply 401 or 400 and save nothing if it fails. While a secret is being changed, accept the old and the new one.
3. If the provider signs a timestamp, check its age now, on arrival. A check after a long wait in the queue rejects genuine events.
4. Take the event id from signed content if you can. An id in an unsigned header can be changed, so a copied request looks like a new event.
5. Insert the raw body, needed headers and provider event id into the inbox. On a duplicate id, reply 2xx and stop.
6. After the insert commits, reply 2xx. If it fails, reply 5xx so that the provider tries again.
7. A worker claims a due row with a time-limited claim, so another worker can take over after a crash.
8. Match the event to a known object. Ignore events that match nothing; never act on a guess.
9. In one transaction, lock and re-read the object, check that the change is allowed, apply it, and mark the inbox row done.
10. On a temporary failure, schedule a later attempt. On a permanent failure or the last attempt, move the row aside and alert.
11. For money or other critical data, regularly compare unfinished objects with the provider's API.

## What must stay true
- **Only a request proven to come from the provider can change data.** Anyone who finds the URL can mark an unpaid order as paid.
- **A 2xx reply means that the event is saved.** inbox. A crash after the reply loses the event, the provider does not resend it, and a paid order stays unpaid.
- **Receiving the same event again has no further effect.** A provider retry adds the credit or ships the order twice.
- **A late event cannot undo a newer result.** A delayed "processing" event turns a completed payout back into an unfinished one.
- **Two different events for one object cannot overwrite each other.** pessimistic-locking (or a conditional update). Two workers both read "pending", and the one handling "processing" writes last, so a paid order looks unpaid.
- **Slow processing does not cause the provider to time out.** The provider resends events or disables the endpoint, and updates stop arriving.
- **A temporary internal failure does not lose an accepted event.** retry. A one-minute database outage leaves some orders wrong until somebody notices.

## Tests worth having
- **Forged request:** Send a valid-looking body with a wrong signature, then change one byte of a correctly signed body. Expect: Both get 4xx, and no inbox row or business change exists.
- **Crash after the reply:** Kill the server immediately after it returns 2xx. Expect: The row is in the inbox and is processed after restart.
- **Two copies at once:** Send the same signed event twice in parallel. Expect: Both get 2xx, and the business change happens once.
- **Wrong order:** Deliver "succeeded" and then an older "processing" event for the same payment. Expect: The payment stays succeeded.
- **Two different events at once:** Pause a worker after it reads the payment for a "processing" event, process "succeeded" in another worker, then resume the first. Expect: The payment ends as succeeded.
- **Worker dies while processing:** Kill the worker after it claims a row and before it commits. Expect: The claim expires, another worker processes the row, and the change happens once.
- **Unknown object:** Send a correctly signed event with a missing or unknown reference id. Expect: No existing object changes, and the event is recorded as ignored.

## getsentry/sentry
Error tracking and performance monitoring platform, written in Python. It receives webhooks from GitHub and other integrations. License: FSL-1.1-ALv2.

**Limits of this example:** The public "control" service saves GitHub webhooks and replies 202 before the signature is checked. The regional service checks it later, when the saved request is replayed. A forged request can therefore use storage and queue space, and the sender is never told about a bad signature. There is no unique constraint on GitHub's delivery id in the payload table, so handlers must tolerate repeats. Requests that are refused with a 4xx reply, run out of attempts, or are older than three days are deleted and counted instead of kept for replay.

**Code and documents:**
- The request is saved first, processing is triggered, and only then is 202 returned. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/integrations/middleware/hybrid_cloud/parser.py#L221-L235
- The regional handler checks the signature over the raw body before parsing it. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/integrations/github/webhook.py#L1490-L1533
- A worker claims rows by moving their due time forward. If it dies, they become due again. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/hybridcloud/tasks/deliver_webhooks.py#L500-L514
- The saved body is replayed as raw bytes, so that the original signature still matches. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/hybridcloud/tasks/deliver_webhooks.py#L1383-L1392
- Attempts are limited, and permanently dropped webhooks are counted and logged. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/hybridcloud/tasks/deliver_webhooks.py#L1244-L1263

**What the authors wrote** (the part after the quote is our reading):
- 2024-02-07 (commit): "avoids keeping transactions open while network requests are being sent" Webhooks first used Sentry's general outbox. Slow deliveries timed out and built up, so they got their own table. https://github.com/getsentry/sentry/commit/6d716c72b6fc
- 2024-02-23 (commit): "The webhooks currently return 404s until the retry limit of 10 attempts and are then discarded." Retrying a permanent rejection only wasted capacity, so the authors stopped it. They did this by counting a 404 as delivered, which hid lost webhooks. The entry from 2026-08-10 repairs that. https://github.com/getsentry/sentry/commit/45d1b394986c
- 2026-03-10 (commit): "The ordering semantics change from strict to best-effort" One failed webhook was delaying unrelated ones. The authors gave up strict order for providers whose handlers tolerate repeats and reordering. At the linked commit this is a list with GitHub, GitLab, Jira and others. All other providers are still delivered in order and stop at a failure. https://github.com/getsentry/sentry/commit/65488d2ccc5b
- 2026-08-10 (commit): "So a webhook the cell refused is reported as delivered." Rejected webhooks were counted as successful. The authors measured about 380,000 of them in one day, unnoticed until then. Dropped and delivered need separate counts. https://github.com/getsentry/sentry/commit/5c2da4a8025f

## medusajs/medusa
Open-source commerce platform, written in TypeScript. One endpoint receives webhooks for all payment providers. License: MIT.

**Limits of this example:** The endpoint puts the raw request on the event bus and replies 200; the signature is checked later by the payment provider module, so a bad signature is not reported to the sender. There is no inbox table: safety after the reply depends on the configured event bus. The endpoint asks for three attempts by default, but the in-memory bus ignores that setting: it logs a failed event without retrying it, and loses waiting events on a crash. Repeats are handled by a cart lock and checks for an existing payment or order, not by a stored event id. Those two checks are read before the lock is taken, so a waiting run can continue with old answers. The default lock is held in memory and covers only one server process. Stripe's library rejects signatures older than five minutes by default, so in our reading a long queue delay can cause a genuine event to be rejected. Some enterprise files in the repository have a separate licence.

**Code and documents:**
- The route queues the raw body with a delay and retry limit, then replies 200. A queueing error gives 400. https://github.com/medusajs/medusa/blob/33ca9c417b79/packages/medusa/src/api/hooks/payment/%5Bprovider%5D/route.ts#L33-L59
- Stripe's library verifies the signature using the raw body. https://github.com/medusajs/medusa/blob/33ca9c417b79/packages/modules/providers/payment-stripe/src/core/stripe-base.ts#L904-L916
- Events without a payment session id are ignored. So are statuses this handler does not process, including failed and canceled. https://github.com/medusajs/medusa/blob/33ca9c417b79/packages/medusa/src/subscribers/payment-webhook.ts#L77-L104
- Processing takes a lock on the cart before capturing the payment. The payment and order were already read above it. https://github.com/medusajs/medusa/blob/33ca9c417b79/packages/core/core-flows/src/payment/workflows/process-payment.ts#L128-L160

**What the authors wrote** (the part after the quote is our reading):
- 2024-02-04 (pull request, merged): "we will do nothing but emit an event with the data received and respond with 200" The authors chose one thin endpoint that queues the work, replacing an endpoint in each payment plugin. https://github.com/medusajs/medusa/pull/6311
- 2025-11-07 (commit): "Lock process payment to prevent ingesting payment processing twice" The title gives the purpose. We infer that queueing and delaying had not stopped two runs from overlapping. https://github.com/medusajs/medusa/commit/9fdc00350a4a
- 2026-06-04 (commit): "complete and place an order against an arbitrary, unrelated cart" An event without a session id removed the query filter and matched an unrelated cart. A valid signature does not prove that an event belongs to your object. https://github.com/medusajs/medusa/commit/0b94a9cb8d3e
- 2026-10-27 (pull request, merged): "The request returns success, and the bad provider is only discovered later by the asynchronous handler." Checks that are cheap and certain moved back into the endpoint, so that the sender sees the error. https://github.com/medusajs/medusa/pull/17538
- 2026-12-11 (pull request, merged): "There was no way to react to a failed payment webhook short of reading logs." After the 200 reply the provider cannot report a failure, so the receiver needs its own failure signal. https://github.com/medusajs/medusa/pull/18249

## juspay/hyperswitch
Open-source payment orchestration platform, written in Rust. It receives callbacks from many payment providers. License: Apache-2.0.

**Limits of this example:** Processing happens inside the HTTP request, without an inbox, so recovery depends mainly on the provider sending the callback again. For some providers, a callback that failed can still be acknowledged. For providers where verification is not mandatory, an unverified callback is accepted only as a hint: the payment status is fetched from the provider instead of being taken from the body. The limit on such callbacks was added switched off by default.

**Code and documents:**
- An unverified callback is rejected if the provider requires verification. Otherwise it passes an optional rate limit before causing a provider call. https://github.com/juspay/hyperswitch/blob/c09b7a4d1c80/crates/router/src/core/webhooks/incoming.rs#L628-L654
- Only a verified body is used directly. Otherwise the code asks the provider for the status. https://github.com/juspay/hyperswitch/blob/c09b7a4d1c80/crates/router/src/core/webhooks/incoming.rs#L1052-L1067
- Callbacks for the same payment are processed one at a time. https://github.com/juspay/hyperswitch/blob/c09b7a4d1c80/crates/router/src/core/webhooks/incoming.rs#L1084-L1102
- When two copies of a dispute arrive together, the database constraint picks one and the other becomes an update. https://github.com/juspay/hyperswitch/blob/c09b7a4d1c80/crates/router/src/core/webhooks/incoming.rs#L2050-L2081

**What the authors wrote** (the part after the quote is our reading):
- 2025-11-18 (pull request, merged): "Status should never be updated once it reaches terminal status" A late callback could reopen a finished payout. The fix added a check on the allowed change. https://github.com/juspay/hyperswitch/pull/10339
- 2026-09-29 (pull request, merged): "When a connector delivers the same dispute webhook twice at nearly the same instant, one of the two requests fails" The constraint already kept the data correct, but the losing request returned a 500 error. The code now handles the constraint error as a normal repeat. https://github.com/juspay/hyperswitch/pull/14489
- 2026-10-05 (pull request, merged): "Adds a rate limiter for incoming connector webhooks that fail source verification." Asking the provider is a safe answer to an unverified callback, but costs a call each time. We read the limit as protection for that fallback. https://github.com/juspay/hyperswitch/pull/14587

## Lessons
- Save first, reply second. Sentry does this; Medusa depends on how durable its event bus is.
- Keep the raw bytes. Sentry replays them unchanged and Medusa passes them to Stripe's library, because the signature covers the exact body.
- Run cheap, certain checks before replying. Medusa moved its provider check back into the endpoint.
- A real signature is not enough. Also check that the event refers to an object you know (Medusa).
- Let a unique constraint decide between simultaneous copies, and treat its error as a normal repeat (Hyperswitch).
- Read the current status after taking the lock. Medusa's workflow reads the payment and order before it.
- Count dropped events separately from delivered ones (Sentry).
- If a callback cannot be verified, use it only as a reason to ask the provider (Hyperswitch).

## What this does not show
The advice on changing secrets, on unsigned event ids and on when to check the timestamp is our own, and so are the failure tests. No example uses the complete flow. We read the code and did not run it.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/receive-webhooks-safely/
