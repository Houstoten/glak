# Webhooks

Tell another organisation's system about an event by sending a signed HTTP request to a URL it registered, and retry until it confirms receipt.

Also called: HTTP Callbacks, Event Callbacks, HTTP Push Notifications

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
