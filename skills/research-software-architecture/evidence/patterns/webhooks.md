# Webhooks

Tell another organisation's system about an event by sending a signed HTTP request to a URL it registered, and retry until it confirms receipt.

Also called: HTTP Callbacks, Event Callbacks, HTTP Push Notifications

## Seen in these pages
- [Take a payment or order and reliably tell other services](../pay-and-notify.md): Tells systems outside your own about the result over HTTP, with saved retries. Saleor and Hyperswitch notify other systems this way.
- [Accept webhooks from another company without losing, faking or repeating them](../receive-webhooks-safely.md): The whole page is the receiving side: check the signature, store the event, answer fast and process once.
- [Send webhooks to customers' servers reliably and safely](../send-webhooks-reliably.md): The whole page is the sending side: store, sign, send, retry and switch off dead addresses.

## In a real project: svix/svix-webhooks
Service that sends webhooks for other products, with a server written in Rust.

- What it does: Each event is saved, then sent as an HTTP request to the address a customer registered. The request is signed over id, time and body. A failed attempt is stored with the time of the next one.
- Limits: The message is saved before it is queued, so a crash between the two can leave it unsent. Receivers can get the same event twice and must check its id.
- The signature covers id, time and body, so a receiver can refuse changed or old requests. https://github.com/svix/svix-webhooks/blob/bae4cd4092d9/server/svix-server/src/worker.rs#L174-L196
- The next attempt is stored, then queued with a delay. https://github.com/svix/svix-webhooks/blob/bae4cd4092d9/server/svix-server/src/worker.rs#L600-L646
- 2022-07-18 (pull request, merged): "avoid flooding the queue with tasks to endpoints which only ever fail" Retries alone let dead addresses use up shared capacity, so an address that fails for too long is switched off. https://github.com/svix/svix-webhooks/pull/566
- 2022-05-25 (commit): "Disallow redirection from worker's HTTP client" The commit gives no reason. We read it as protection: a redirect could lead the sender to an internal address. https://github.com/svix/svix-webhooks/commit/ca98e6c2619c

## Problem
A system needs to know when something changes in a service it does not control, such as a payment that settles hours later. Polling is slow or wasteful, and the two parties do not share a message broker.

## How it works
The receiver registers an HTTPS URL and gets a signing secret. The sender stores each event durably, then posts it with a stable event id, the time of the attempt and a signature over the id, the time and the exact body. Any 2xx reply means received. Anything else is retried with growing, randomised delays, over days if the sender supports it. The receiver checks the signature on the raw bytes and the age of the attempt, stores the event under its unique id, replies at once, and does the work afterwards from its own queue. Delivery is therefore at least once and in no particular order.

## Fits when
- Events go to systems owned by other organisations or teams that cannot join your broker

## Leave it out when
- Both sides are yours; message-broker or publish-subscribe gives stronger delivery and replay
- The receiver is a browser or a device behind NAT; use server-sent-events or websocket
- Every change is needed in strict order; offer a feed read with cursor-based-pagination

## Costs
- The receiver must run a public endpoint and defend it
- Every handler must cope with duplicates and disorder
- Retries end at some point, so events can still be lost
- The sender must run a delivery system with logs and replay

## Instead of it
- [Message Broker](message-broker.md): Take a broker when both sides belong to the same organisation and can share it.
- [Publish-Subscribe](publish-subscribe.md): Decouple event producers from consumers by routing messages through a broker that fans out each published message to all interested subscribers asynchronously.
- [Server-Sent Events](server-sent-events.md): Push real-time updates from server to client over a persistent unidirectional HTTP connection using the browser-native EventSource API and text/event-stream protocol.
- [WebSocket](websocket.md): Establish a persistent full-duplex channel over a single TCP connection, enabling bidirectional real-time data exchange between client and server without repeated HTTP overhead.

## Needs
- [Idempotent Operations](idempotent-operations.md): A lost answer leads to a second delivery, so the receiver must recognise the event id.
- [Webhook Signature Verification](webhook-signature-verification.md): The address is public, so the receiver needs proof of who sent the request.

## Often used together in the pages
[Retry](retry.md), [Dead Letter Queue](dead-letter-queue.md), [Idempotent Operations](idempotent-operations.md), [Webhook Signature Verification](webhook-signature-verification.md), [Pessimistic Locking](pessimistic-locking.md), [Reconciliation](reconciliation.md)
