# Publish-Subscribe

Decouple event producers from consumers by routing messages through a broker that fans out each published message to all interested subscribers asynchronously.

Also called: Pub/Sub, Publisher-Subscriber, Pub-Sub Messaging, Fan-Out Messaging

## Seen in these pages
- [Cache expensive reads without leaving stale data behind after a write](../cache-with-safe-invalidation.md): Broadcast purges when each server or region holds its own copy.
- [Manage settings for development, test and production](../manage-configuration-across-environments.md): Tells every running process that a stored setting changed, so it can read the value again.
- [Take a payment or order and reliably tell other services](../pay-and-notify.md): Delivers one event to several services without the payment code knowing them.
- [Show changes in open browser tabs at once, without gaps after a lost connection](../push-live-updates-to-browsers.md): Carries each change from the server that saved it to every server that holds an interested connection.

## Problem
In distributed and cloud-based systems, components need to announce events to multiple consumers as they occur. Direct point-to-point messaging forces every sender to maintain awareness of all receivers, creating tight coupling that prevents independent scaling and deployment.

## How it works
Introduce an asynchronous messaging subsystem — a message broker or event bus — between publishers and subscribers. Publishers emit messages to named topics or channels using a standardized message format without any knowledge of which subscribers exist or how many are listening. Subscribers register interest in specific topics and receive copies of all matching messages delivered to individual output channels.

## Fits when
- Broadcasting events to a significant or dynamically changing number of consumers
- Integrating systems across different platforms, programming languages, or communication protocols
- Consumers do not require real-time synchronous responses from the producer
- Systems designed to support eventual consistency models for their data

## Leave it out when
- Application has only a few consumers needing significantly different data from the producer
- Near real-time synchronous interaction between producer and consumer is required
- Simple monolithic applications with in-process notification needs where Observer pattern suffices
- Message ordering must be strictly guaranteed across all consumers without partitioning

## Costs
- No guaranteed message ordering unless partitioned or FIFO topics are used
- Delivery guarantees vary by broker from at-most-once to exactly-once adding design complexity
- Eventual consistency between publish and consume with potential data staleness
- Debugging difficulty due to asynchronous event chains that are hard to trace end-to-end

## Instead of it
- [Mediator](mediator.md): Define an intermediary object that encapsulates how a set of objects interact, promoting loose coupling by preventing direct references between colleagues and centralizing their coordination logic.
- [Interest Management](interest-management.md): On the server, decide again and again which objects each client needs and may know, and send only those, with a clear message when an object appears or vanishes.
- [Request-Reply](request-reply.md): Get an answer through a message broker by sending a request with a reply address and an id, and matching the reply to the request by that id.
- [Webhooks](webhooks.md): Tell another organisation's system about an event by sending a signed HTTP request to a URL it registered, and retry until it confirms receipt.

## Often used together in the pages
[Outbox Pattern](outbox.md), [Retry](retry.md), [Idempotent Operations](idempotent-operations.md), [Publish After Commit](publish-after-commit.md), [Distributed Cache](distributed-cache.md), [Cache-Aside](cache-aside.md)
