# At-Least-Once Delivery

Send a message again until the receiver confirms that its work is saved, so that a crash cannot lose it, and accept that the same message sometimes arrives more than once.

Also called: At Least Once, Acknowledge After Processing, Redelivery Until Acknowledged, Delivery Guarantee, Manual Ack

## Seen in these pages
- [Run background jobs with retries](../background-jobs-with-retries.md): A job stays in the queue until a worker reports success, so a crash causes a repeat and not a loss.
- [Take in a stream of events and count each one once, even after crashes and resends](../ingest-events-without-double-counting.md): Output is stored first and the position second, and events that are read again are recognized by their id.
- [Make a request safe to repeat](../make-a-request-safe-to-repeat.md): The reason why a queued job can arrive twice. The job needs the same protection as a request.
- [Take a payment or order and reliably tell other services](../pay-and-notify.md): The relay publishes an event again until the broker confirms it, and consumers skip event ids that they already handled.
- [Accept webhooks from another company without losing, faking or repeating them](../receive-webhooks-safely.md): The provider sends the callback again until it gets a 2xx reply, and the reply is sent only after the event is saved.

## In a real project: mozilla/gcp-ingestion
The service that receives usage data from Firefox and other Mozilla products and brings it to the warehouse.

- What it does: A message is confirmed to the queue only after it was delivered to the next queue or to the error queue. Repeats are allowed, and most are removed later by document id.
- Limits: Removing repeats once a day in the warehouse is fine for statistics. It is too late for payments or emails, where the consumer must check before it acts.
- The rule for confirming, and what to do if it cannot be kept. https://github.com/mozilla/gcp-ingestion/blob/f6fb7bac6196/docs/architecture/decoder_service_specification.md#L159-L170
- The stream removes repeats only within ten minutes. A daily job keeps one row for each document. https://github.com/mozilla/gcp-ingestion/blob/f6fb7bac6196/docs/architecture/decoder_service_specification.md#L179-L189
- 2021-03-18 (pull request, merged): "Both of these features have been removed from the infrastructure." One of them was the Redis store (Memorystore) that remembered seen ids in the stream. The change gives no reason. Repeats are now mainly handled in the warehouse. https://github.com/mozilla/gcp-ingestion/pull/1610

## Problem
A worker takes a message "send the invoice" and crashes. If the message was removed when it was taken, the invoice is never sent. If it is removed only after the work, the worker may crash after sending and before confirming, and the invoice is sent twice. The sender has the same problem.

## How it works
Choose repetition over loss, at each step of the way. The sender repeats until the broker confirms that the message is stored. The broker keeps the message until the consumer confirms it (an acknowledgement, or a saved offset in Kafka), and delivers it again after a timeout or a lost connection. The consumer confirms only after the result is stored. Repeats will happen, so the consumer must be safe to repeat, usually by saving the message id in the same transaction as the result. This is the normal default of most queues.

## Fits when
- Losing a message is worse than handling it twice, as with orders, payments, emails and webhooks
- Work moves between services, workers or systems through a queue, a log or HTTP calls with retries

## Leave it out when
- The work and the data are in one database; do both in one transaction and send no message
- A lost message does not matter, such as one sensor value of many; confirm on receipt (at most once)
- The effect cannot be made safe to repeat and a repeat is worse than a loss; record the attempt first and let a person check unclear cases

## Costs
- Each consumer must handle repeats, also at the same time as the first run
- Messages can arrive in a different order after a repeat
- A message that always fails comes back for ever if there is no limit

## Needs
- [Idempotent Operations](idempotent-operations.md): The same message can arrive again after a crash or a timeout, so handling it twice must change nothing more.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Retry](retry.md), [Dead Letter Queue](dead-letter-queue.md), [Heartbeat and Lease](heartbeat-lease.md), [Outbox Pattern](outbox.md), [Reconciliation](reconciliation.md)
