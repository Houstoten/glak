# Take a payment or order and reliably tell other services

Charge the customer at most once per request, record the result, and make sure every interested service eventually learns about it, even when the process or the network fails halfway.

## In short

**Usual way:** Most teams let the payment provider host the payment page or form, and complete the order when the provider's webhook arrives. They store the provider's event or payment id, so that a repeated message does nothing, and they send emails from a background job. Stripe's documentation requires the webhook, so we are fairly sure of this part. You need an outbox when a second service of your own must not miss the payment.

**Simpler option:** The usual way: use the provider's hosted checkout, complete the order when its signed webhook arrives, store the event id so that a repeat changes nothing, and check unfinished orders with the provider on a schedule. If you call the provider yourself: Use one orders table with a unique idempotency key and a status column, pass the same key to the provider, and run a scheduled job that re-checks unfinished rows with the provider and performs the follow-up work. Add an outbox when a second service needs the result.

**Too much when:** Everything that reacts to the payment lives in the same database and can be written in the same transaction. The provider hosts the whole checkout and you only display its status.

**Traps:**
- **One customer request causes at most one charge.** A double click or a retry after a timeout charges the customer twice.
- **Every charge attempt has a local record before the provider is called.** finite-state-machine with a saved pending or unknown status. A crash during the call leaves the customer charged for an order that support cannot find.
- **A committed payment result always has a saved event, and a rolled-back result never has one.** outbox. A crash just after commit leaves a paid order that is never shipped, or a service acts on an order that was rolled back.
- **A saved event is eventually published, even if the broker is down for a while.** retry. Orders paid during a short broker outage never reach shipping or accounting.

**Try first:** Kill the process after the provider accepts the charge and before the result is saved. Restart and run reconciliation. Expect: The payment becomes successful, one outbox event exists, and the provider shows one charge.

**Sources:**
- Stripe documentation, fulfill orders: "You must use webhooks to make sure fulfillment happens for every payment" https://docs.stripe.com/checkout/fulfillment
- Payneteasy, a company that connects shops with payment providers, 2026: The client stopped waiting after 10 seconds, but the bank answered after 12–15 seconds. The shop showed a failed payment and tried again, so one cart got two authorizations. The fix was a status for "unknown", asking the provider for up to 60 seconds, and the same key for each retry. The team saw no duplicates over the next two weeks. https://dev.to/payneteasy/a-client-timeout-is-not-a-decline-3nme
- killbill/killbill: A transaction row is created when the state machine leaves its current state. New rows start as UNKNOWN. https://github.com/killbill/killbill/blob/ff0dfcf7d540/payment/src/main/java/org/killbill/billing/payment/core/sm/payments/PaymentLeavingStateCallback.java#L42-L54
- saleor/saleor: Events raised inside a transaction wait for the commit. This prevents early events but does not save them. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/core/utils/events.py#L19-L28
- juspay/hyperswitch: An event id derived from the payment and event type prevents a second notification for the same change. https://github.com/juspay/hyperswitch/blob/c09b7a4d1c80/crates/router/src/core/webhooks/outgoing.rs#L379-L415

## Fits when
- An external provider moves the money, and other services (shipping, email, accounting) act on the result.
- A lost or repeated notification has a real cost, such as an unshipped paid order or a double refund.
- Clients, browsers or workers may retry the same request.

## Too much when
- Everything that reacts to the payment lives in the same database and can be written in the same transaction.
- The provider hosts the whole checkout and you only display its status.
- The only follow-up is a non-critical email that a person can resend.

## Simpler option
The usual way: use the provider's hosted checkout, complete the order when its signed webhook arrives, store the event id so that a repeat changes nothing, and check unfinished orders with the provider on a schedule. If you call the provider yourself: Use one orders table with a unique idempotency key and a status column, pass the same key to the provider, and run a scheduled job that re-checks unfinished rows with the provider and performs the follow-up work. Add an outbox when a second service needs the result.

## What most teams do
Most teams let the payment provider host the payment page or form, and complete the order when the provider's webhook arrives. They store the provider's event or payment id, so that a repeated message does nothing, and they send emails from a background job. Stripe's documentation requires the webhook, so we are fairly sure of this part. You need an outbox when a second service of your own must not miss the payment.

**The examples below:** Saleor is closest to an ordinary shop, although it supports many providers. Kill Bill and Hyperswitch are payment platforms, so they handle many providers and unclear results in much more detail.
- Stripe documentation, fulfill orders (official docs): "You must use webhooks to make sure fulfillment happens for every payment" The usual flow starts the follow-up work from the provider's message, not from the customer's return to the site. https://docs.stripe.com/checkout/fulfillment
- Stripe documentation, webhook best practices (official docs): "You can guard against duplicated event receipts by logging the event IDs you've processed, and then not processing already-logged events." Saving event ids is the documented simple protection against repeated messages. https://docs.stripe.com/webhooks
- AWS Prescriptive Guidance, transactional outbox pattern (official docs): "You're building an event-driven application where a database update initiates an event notification" The outbox is advised for applications that send events between services, not for every shop. https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Payneteasy, a company that connects shops with payment providers, 2026:** The client stopped waiting after 10 seconds, but the bank answered after 12–15 seconds. The shop showed a failed payment and tried again, so one cart got two authorizations. The fix was a status for "unknown", asking the provider for up to 60 seconds, and the same key for each retry. The team saw no duplicates over the next two weeks. "The mistake was treating a timeout as a decline. A timeout is a third state: unknown." **For you:** Give "unknown" its own status, and make your timeout longer than the one of the provider. The author sells something here: Payneteasy sells software for payments; the fix in the report does not need it. https://dev.to/payneteasy/a-client-timeout-is-not-a-decline-3nme
- **Twilio, a service for phone calls and messages, 2013:** Balances were kept in Redis. After a restart with a wrong configuration they were lost and could not be written. The automatic top-up saw a balance of zero and charged cards again and again. This affected 1.4% of customers. A separate record in a relational database helped to repair the balances. "the billing system charged customer credit cards to increase account balances without being able to update the balances themselves" **For you:** Check that you can save the result before you charge, and keep a second record of the money that you can compare. https://www.twilio.com/blog/2013/07/billing-incident-post-mortem-breakdown-analysis-and-root-cause.html
- **A developer at Shopify, a product for online shops, 2022:** Shopify compares its own payment records with those of its financial partners. Many differences are repaired automatically, and developers look at the rest. Each difference is stored, so the team knows how often it happens. "In case of a mismatch, we record the anomaly in our database." **For you:** Run a regular comparison with the provider from the start, and save each difference before you repair it. https://shopify.engineering/building-resilient-payment-systems

Not found: A report about a lost or doubled event to other systems after a payment had succeeded.

## Patterns in it
- [Idempotent Operations](patterns/idempotent-operations.md): One key per logical payment, enforced by a unique constraint and sent to the provider. Consumers also skip event ids they have already handled.
- [Finite State Machine](patterns/finite-state-machine.md): Names every payment status, including "unknown", and allows only valid transitions, so a timeout is not treated as a failure.
- [Outbox Pattern](patterns/outbox.md) (optional): Saves the event in the same transaction as the status change. A relay publishes it afterwards. Needed when another service or a message queue must learn of the payment. If the follow-up is a row or a job in the same database, write it in the same transaction.
- [Retry](patterns/retry.md): Republishes events until the broker or receiver confirms them, with backoff. Repeats a charge only with the same key.
- [Reconciliation](patterns/reconciliation.md): Finds payments left pending or unknown, asks the provider for the real result, and applies it through the normal transition code.
- [Pessimistic Locking](patterns/pessimistic-locking.md): Lets one worker at a time change a payment, and re-reads its status after taking the lock. A conditional update (optimistic-concurrency-control) is an equal substitute.
- [Saga](patterns/saga.md) (optional): Refunds or voids the payment when a later step, such as reserving stock, cannot finish.
- [Publish-Subscribe](patterns/publish-subscribe.md) (optional): Delivers one event to several services without the payment code knowing them.
- [Dead Letter Queue](patterns/dead-letter-queue.md) (optional): Holds events that keep failing, so that a person can inspect and replay them.
- [Timeout](patterns/timeout.md): Limits the wait for the provider. After it, the payment is unknown and not failed.
- [Publish After Commit](patterns/publish-after-commit.md) (optional): Sends the event in a callback after the commit, as Saleor does. It prevents early events but loses them in a crash, so use it only for events that you can afford to lose.
- [Webhooks](patterns/webhooks.md) (optional): Tells systems outside your own about the result over HTTP, with saved retries. Saleor and Hyperswitch notify other systems this way.
- [Webhook Signature Verification](patterns/webhook-signature-verification.md) (optional): Checks that a message about a payment really comes from the provider. Required if you accept such messages.
- [At-Least-Once Delivery](patterns/at-least-once-delivery.md): The relay publishes an event again until the broker confirms it, and consumers skip event ids that they already handled.
- [Choreography](patterns/choreography.md): Shipping, email and accounting react to the stored payment event, and the payment code does not call them.
- [Polling Publisher](patterns/polling-publisher.md): The relay reads unsent outbox rows, publishes them, and marks each one sent only after confirmation.

## Related pages
- [Accept webhooks from another company without losing, faking or repeating them](receive-webhooks-safely.md)
- [Keep a search index in step with the database without losing or reversing changes](keep-search-in-sync-with-the-database.md)
- [Know when an item that passes through several services is finished](know-when-an-item-is-finished-across-services.md)
- [Run background jobs with retries](background-jobs-with-retries.md)

## How it fits together
Our summary, not evidence.
1. Receive the request with an idempotency key. If the key exists, return the stored result or the current status. If the same key arrives with a different amount or order, refuse it.
2. Insert the payment as pending or unknown and commit, before contacting the provider.
3. Call the provider with the same key and a timeout, with no database transaction open. This is for an unknown result. After a definite refusal, such as a declined card, a new attempt needs a new key, because a provider such as Stripe can answer the old key with the stored failure (API version 1).
4. If the answer is clear, open a transaction, lock and re-read the payment, change its status, insert the outbox event, and commit.
5. If the call times out or the answer is unclear, leave the payment unknown. Do not mark it failed or charge again with a new key.
6. If the provider sends its own messages about payments, check the signature, and use the same transition and outbox code. They can arrive twice, late, or before your own call returns.
7. The relay reads unsent outbox rows, publishes them, and marks each one sent only after confirmation.
8. Each consumer records the event id in the same transaction as its own work and ignores repeats.
9. On a schedule, reconcile old pending and unknown payments with the provider, using the same transition and outbox code.
10. If the provider does not know the payment, wait until the original call can no longer arrive. Then repeat it with the same key or close it as failed. Providers may forget a key after some time, so check how long yours keeps it. After that, a repeated call is a new charge.
11. If the money was taken but the order cannot be completed, record and run a refund with its own idempotency key.

## What must stay true
- **One customer request causes at most one charge.** A double click or a retry after a timeout charges the customer twice.
- **Every charge attempt has a local record before the provider is called.** finite-state-machine with a saved pending or unknown status. A crash during the call leaves the customer charged for an order that support cannot find.
- **A committed payment result always has a saved event, and a rolled-back result never has one.** outbox. A crash just after commit leaves a paid order that is never shipped, or a service acts on an order that was rolled back.
- **A saved event is eventually published, even if the broker is down for a while.** retry. Orders paid during a short broker outage never reach shipping or accounting.
- **An unclear provider answer is eventually resolved.** reconciliation. After a timeout, the customer sees "processing" forever although the bank took the money.
- **A slow worker cannot replace a newer status with an older one.** pessimistic-locking (or a conditional update). A captured payment goes back to authorised, and may be captured again.
- **Receiving an event twice has the same effect as receiving it once.** idempotent-operations in the consumer. The customer gets two parcels or two emails.

## Tests worth having
- **Crash after the charge:** Kill the process after the provider accepts the charge and before the result is saved. Restart and run reconciliation. Expect: The payment becomes successful, one outbox event exists, and the provider shows one charge.
- **Crash before the charge:** Kill the process after the pending payment is committed and before the provider is called. Restart and run reconciliation. Expect: The payment is charged once with the same key or closed as failed. It does not stay pending.
- **Crash after commit:** Kill the process right after the status transaction commits and before the relay runs. Expect: The relay publishes the saved event after restart.
- **Same request twice at once:** Send two identical requests with the same key in parallel. Expect: One payment row and one provider charge. Both callers get the same payment id.
- **Provider timeout:** Make the provider accept the charge but hold its response past the client timeout. Expect: The status stays unknown, no second charge is made, and reconciliation later marks it successful.
- **Stale reconciliation:** Pause reconciliation after it reads a pending payment, complete the payment elsewhere, then resume. Expect: Reconciliation re-reads the status and changes nothing.
- **Repeated event:** Stop the relay after it publishes and before it marks the row sent, then restart it. Expect: The event is published twice and each consumer performs its work once.

## killbill/killbill
Open-source subscription billing and payments platform, written in Java. License: Apache-2.0.

**Limits of this example:** The event is written through the transaction's own database connection, but if that write raises an EventBusException the code only logs it, so the status can still commit without an event. A repeated transaction key is rejected by a code check for an earlier success; the table's index on that key is not unique. The timed repair of a single transaction is scheduled by a payment event. After a crash before any event is saved, a separate scan finds unfinished attempts, but only payments made through a control plugin have an attempt record. Other payments wait until somebody reads or continues them. Outgoing push notifications stop after a configured number of retries.

**Code and documents:**
- A transaction row is created when the state machine leaves its current state. New rows start as UNKNOWN. https://github.com/killbill/killbill/blob/ff0dfcf7d540/payment/src/main/java/org/killbill/billing/payment/core/sm/payments/PaymentLeavingStateCallback.java#L42-L54
- Exceptions and timeouts become an unknown status that the repair job can fix, not a failure. https://github.com/killbill/killbill/blob/ff0dfcf7d540/payment/src/main/java/org/killbill/billing/payment/core/sm/payments/PaymentOperation.java#L84-L110
- The transaction status, payment state and event are written inside one database transaction. https://github.com/killbill/killbill/blob/ff0dfcf7d540/payment/src/main/java/org/killbill/billing/payment/dao/DefaultPaymentDao.java#L430-L468
- The event uses the same database connection. The catch block shows the logged-only failure. https://github.com/killbill/killbill/blob/ff0dfcf7d540/payment/src/main/java/org/killbill/billing/payment/dao/DefaultPaymentDao.java#L848-L857
- The repair job runs this under the account lock, and re-reads the status before asking the payment plugin. https://github.com/killbill/killbill/blob/ff0dfcf7d540/payment/src/main/java/org/killbill/billing/payment/core/janitor/IncompletePaymentTransactionTask.java#L136-L155

**What the authors wrote** (the part after the quote is our reading):
- 2014-07-11 (commit): "Move payment bus events from within DAO transaction" The title is ambiguous, but the change adds the event write inside the transaction that saves the payment result. We read it as tying the two together; the authors do not state a reason. https://github.com/killbill/killbill/commit/ee0fd125bd8b
- 2014-09-22 (commit): "move payment/transaction in a ERRORED/UNKNOWN state by asking the plugin what the latest state is" The project added reconciliation soon after the state machine. In our view, this accepts that some provider calls end without a clear answer. https://github.com/killbill/killbill/commit/98d54afd2558
- 2015-09-04 (commit): "make sure that we go through all our retries and eventually give up" Repair of a transaction that stayed pending or unknown looped without end. The fix gave the repair job a retry limit. https://github.com/killbill/killbill/commit/9178b21aaa27
- 2017-10-25 (issue): "the `paymentTransaction` is refreshed outside the account lock" A user reported that repair could overwrite a newer status, in fewer than 1 in 1,000 cases by their estimate. Taking a lock was not enough, because the data had been read before it. https://github.com/killbill/killbill/issues/809
- 2017-10-26 (commit): "concurrency issue that update the payment status with outdated status" This fixes the reported race. The current code reads the transaction again inside the lock. https://github.com/killbill/killbill/commit/85c0274ada0e
- 2022-02-16 (issue): "it is not held until the top level state machine transitions" A maintainer reports another race. Simply reading a payment can start the repair while the first operation is still finishing, because the lock is released too early. A fix that takes the lock again was merged in 2024 (pull request 2062). The authors could not reproduce the race, so they could not confirm the fix. The issue is still open. https://github.com/killbill/killbill/issues/1599

## saleor/saleor
Open-source e-commerce platform with a GraphQL API, written in Python and Django. License: BSD-3-Clause.

**Limits of this example:** There is no outbox. Order events run in an after-commit callback that creates delivery records and queues Celery tasks, so a crash between the commit and the callback can lose the event. In the checkout path linked here, the payment gateway is called inside a database transaction that holds the checkout and payment rows. Failed order creation leads to a refund or void call rather than a saved, separately retried refund step.

**Code and documents:**
- Events raised inside a transaction wait for the commit. This prevents early events but does not save them. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/core/utils/events.py#L19-L28
- The checkout and payment rows are locked, and the payment is checked again after processing and refunded if it became inactive. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/checkout/complete_checkout.py#L1921-L1959
- A repeated or concurrent completion finds the checkout gone and returns the existing order. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/checkout/complete_checkout.py#L1961-L1999
- The payload and its delivery records are saved together, in a transaction separate from the order. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/webhook/transport/asynchronous/transport.py#L407-L418

**What the authors wrote** (the part after the quote is our reading):
- 2020-09-03 (pull request, merged): "fix for calling the order_created before we saved the order" The order event could run before the order was saved. The fix was an after-commit callback. https://github.com/saleor/saleor/pull/6095
- 2022-09-09 (pull request, merged): "prevent calling webhooks with not-yet-existing objects" The same rule moved into one shared helper for all mutations. We infer that remembering it at each call site had not been reliable. https://github.com/saleor/saleor/pull/10606
- 2022-10-17 (pull request, merged): "We should call refund or void when any error appeared in the process of order creation." Some validation errors after payment left the money taken. Every failure path after a charge needs a compensating step. https://github.com/saleor/saleor/pull/10952
- 2022-10-27 (pull request, merged): "splitting transaction to have a potential long lasting payment call out of transaction (unlock stock rows)" The authors say checkouts for the same product could break because stock rows stayed locked during payment. They moved the call out of that transaction and reserve stock briefly instead. https://github.com/saleor/saleor/pull/11069

## juspay/hyperswitch
Open-source payment orchestration platform, written in Rust, that connects merchants to many payment providers. License: Apache-2.0.

**Limits of this example:** This example covers the notification half. The event is inserted by a separate step after the payment update, not in the same transaction, so a crash between them can lose it. A crash after the event is saved but before its retry task is saved also loses it, because a repeated call finds the event and stops. Retries end early if the payment has since moved to another status, so the merchant may never receive the older event. If adding the retry task fails, the error is logged and the first delivery still runs, but without a scheduled retry.

**Code and documents:**
- An event id derived from the payment and event type prevents a second notification for the same change. https://github.com/juspay/hyperswitch/blob/c09b7a4d1c80/crates/router/src/core/webhooks/outgoing.rs#L379-L415
- The retry task is saved before the first delivery starts in the background, so a crash during delivery can be recovered. https://github.com/juspay/hyperswitch/blob/c09b7a4d1c80/crates/router/src/core/webhooks/outgoing.rs#L425-L469
- Retries follow a schedule and end in an explicit status that operators can query. https://github.com/juspay/hyperswitch/blob/c09b7a4d1c80/crates/router/src/workflows/outgoing_webhook_retry.rs#L545-L556

**What the authors wrote** (the part after the quote is our reading):
- 2023-04-13 (pull request, merged): "db was not getting updated to record that a successful notification has been delivered to the merchant" Early code sent the notification but never saved that it had. Without that record, retries cannot know what is unfinished. https://github.com/juspay/hyperswitch/pull/871
- 2024-02-27 (pull request, merged): "a process tracker task is added before sending the webhook" The authors say they do not control the background thread that sends the webhook, so they save the retry before starting it. https://github.com/juspay/hyperswitch/pull/3842
- 2025-03-20 (pull request, merged): "Each request checks for the event, finds nothing (since it’s not committed yet), and proceeds to insert." The unique constraint already stopped duplicates, but caused many errors. The Redis lock reduces that noise; we read the constraint as the real protection. https://github.com/juspay/hyperswitch/pull/7579
- 2025-05-15 (pull request, merged): "We should be searching by merchant ID and idempotent event ID instead of searching by merchant ID and event ID" The check added with the lock searched for a new random id, so it could never find the earlier event. Only the unique constraint still stopped duplicates until this fix was merged in August 2025. Test that a duplicate check really finds a duplicate. https://github.com/juspay/hyperswitch/pull/8034

## Lessons
- Save the payment before calling the provider, and treat a timeout as "unknown" (Kill Bill).
- Running code after commit stops events from being sent too early, but does not stop them from being lost (Saleor). Only an event saved in the same transaction does both.
- Read the status again after taking the lock. Kill Bill's repair job had a lock and still wrote old data. Hold the lock until the whole operation is finished.
- Do not hold widely shared locks during a provider call (Saleor).
- Save the retry before the first attempt, not after it fails (Hyperswitch).
- Limit automatic repair (Kill Bill). We add that a payment still unresolved after the limit should be shown to a person.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/pay-and-notify/
