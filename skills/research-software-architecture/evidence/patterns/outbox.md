# Outbox Pattern

Guarantee atomic publication of domain events by writing outbound messages to a database outbox table within the same transaction as business data.

Also called: Transactional Outbox, Outbox Table Pattern, Reliable Event Publishing

## Seen in these pages
- [Choose an API style: REST, GraphQL, gRPC or messages](../choose-an-api-style.md): Saves a message in the same transaction as the data change, so that a crash does not lose it.
- [Keep all data in one relational database, or move some of it to a different kind of store](../choose-where-to-store-data.md): Saves the order to change the second store in the same transaction as the change in the main database. PostHog does this for some deletions.
- [Let parts of one application call each other directly, or through events](../direct-calls-or-events.md): Stores an event together with the change, so that a crash does not lose it.
- [Choose how application data reaches a warehouse for reports](../move-app-data-to-a-warehouse.md): Saves an event in the same transaction as the data change, so neither exists without the other.
- [Share one database, or let each part own its data](../share-a-database-or-own-the-data.md): Saves the message about a change together with the change, so that the copies of other parts are not missed.
- [Run background jobs with retries](../background-jobs-with-retries.md): Saves the job with the business change, then forwards it. Required when the queue is outside the business database and the job must not be lost after the change is saved.
- [Break a circular dependency between modules or services](../break-a-circular-dependency.md): Between services, saves the event in the same transaction as the change, so a crash cannot lose it.
- [Cache expensive reads without leaving stale data behind after a write](../cache-with-safe-invalidation.md): Record the purge in the same transaction as the write, so that a crash after commit cannot lose it. Use it when the TTL is too long to be the only backstop.
- [Delete everything about a user or customer, in every store, and be able to show it](../delete-a-users-data-completely.md): Saves the deletion request in the same transaction as the mark. Workers start from this saved row, not from a message that can be lost.
- [Keep a copy of your data in another team's or company's system up to date](../keep-a-copy-in-another-system-up-to-date.md): Saves each change as a message. Needed when the receiver must see every step, not only the latest state.
- [Keep a search index in step with the database without losing or reversing changes](../keep-search-in-sync-with-the-database.md): Records "record X changed" in the same transaction as the change. A database trigger writing to a log table also works. Needed when a missing update is not acceptable until the next full rebuild.
- [Know when an item that passes through several services is finished](../know-when-an-item-is-finished-across-services.md): Saves a result and its message together. Without it, the regular check must send lost messages again.
- [Run a long workflow that survives crashes](../long-running-workflow-that-survives-crashes.md): Saves the new state and the next tasks or timers together, so a crash cannot leave one without the other.
- [Make a request safe to repeat](../make-a-request-safe-to-repeat.md): Saves the wish to call another service together with the change, so that a worker can send it later with a fixed key.
- [Tell people about events without flooding them](../notify-people-without-flooding-them.md): Saves the notification work in the same transaction as the event, for messages that must not be lost in a crash.
- [Take a payment or order and reliably tell other services](../pay-and-notify.md): Saves the event in the same transaction as the status change. A relay publishes it afterwards. Needed when another service or a message queue must learn of the payment. If the follow-up is a row or a job in the same database, write it in the same transaction.
- [Show changes in open browser tabs at once, without gaps after a lost connection](../push-live-updates-to-browsers.md): Saves the event in the same transaction as the change, to cover a crash between commit and publish. Without it, such a crash leaves tabs outdated, with no gap in the numbers, until the next full load.
- [Send webhooks to customers' servers reliably and safely](../send-webhooks-reliably.md): Saves the event in the same transaction as the business change, and later creates one delivery per matching endpoint. Needed when customers depend on every event. Without it, a crash between saving and sending loses the event.
- [Show who changed what, and undo it](../show-who-changed-what-and-undo-it.md): Carries entries to a second, protected store without losing them after a crash.
- [Keep an application usable without a connection and send the changes later](../work-offline-and-sync-later.md): Saves each change and the order to send it together on the device. It is sent later by a separate step.

## Problem
In distributed systems, a service frequently needs to perform two operations atomically: persist a state change to its local database and notify other services of that change via a message broker. This is the dual-write problem.

## How it works
The service writes its business entity mutation and a corresponding event record into the same database transaction. The event is stored in a dedicated outbox table (relational databases) or as an embedded document property (NoSQL databases). A separate message relay component asynchronously reads unprocessed outbox entries and publishes them to the message broker.

## Fits when
- Microservices that must atomically update their database and publish domain events to a message broker
- Event-driven architectures where services communicate through asynchronous events
- Systems implementing Saga orchestration or choreography that rely on reliable event delivery
- CQRS architectures where write-side state changes must propagate to read-side projections

## Leave it out when
- Simple single-service applications with no need to notify external systems of state changes
- Systems where strong immediate consistency across all services is non-negotiable and 2PC is acceptable
- When consumers cannot be made idempotent and duplicate processing carries unacceptable business risk
- Synchronous request-response patterns where the caller needs an immediate confirmed downstream response

## Costs
- Provides at-least-once delivery only, requiring all consumers to implement idempotent processing
- Introduces eventual consistency between source and downstream services
- CDC relay requires managing Kafka Connect infrastructure, connectors, and consumer lag monitoring
- Outbox event payloads become part of the service public API, requiring backward-compatible schema evolution

## Instead of it
- [Dual Write](dual-write.md): Keep an old and a new copy of the same data current during a migration by writing every change to both, while exactly one of them is authoritative.
- [Two-Phase Commit](two-phase-commit.md): Make one transaction commit in several databases or shards, or in none, by asking each to promise first and then recording one durable decision.
- [Publish After Commit](publish-after-commit.md): Send an event or start a job only after the database transaction that caused it has committed, so nobody acts on a change that was rolled back or is not visible yet.

## Needs
- [Publish-Subscribe](publish-subscribe.md): Decouple event producers from consumers by routing messages through a broker that fans out each published message to all interested subscribers asynchronously.
- [Repository](repository.md): Mediate between the domain and data mapping layers using a collection-like interface for accessing and persisting aggregate roots, decoupling domain logic from persistence infrastructure.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Retry](retry.md), [Reconciliation](reconciliation.md), [Dead Letter Queue](dead-letter-queue.md), [Optimistic Concurrency Control](optimistic-concurrency-control.md), [Change Data Capture (CDC)](change-data-capture.md)
