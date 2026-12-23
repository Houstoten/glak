# Subscription Authorization

Deliver each live event only to connections whose user may see it at that moment, not to everyone who was allowed when the connection opened.

Also called: Per-Event Authorization, Channel Authorization, Realtime Access Control

## Seen in these pages
- [Let several people edit the same document at the same time](../edit-one-document-together.md): Checks who may read and who may write, also for a connection that was opened earlier.
- [Show changes in open browser tabs at once, without gaps after a lost connection](../push-live-updates-to-browsers.md): Checks for every event that this connection's user may see it now, not only when the connection opened.

## Problem
An ordinary request is checked each time. A live connection is checked once, when it opens or subscribes, and may then stay open for days. A person who is removed from a group, logs out or loses a role keeps receiving private events in an open tab.

## How it works
Check at three times. On connect, verify the user. On subscribe, check that the user may read the topic, and never treat a topic name that is hard to guess as a check. On delivery, check each event for each connection, using the event's own group or record and the user's current access. Take these facts from server data, not from the client. Memberships can be cached to keep this fast, but a change must clear the cache on every server, and a short maximum age must limit the harm if that message is lost. When access ends, also end the subscription and tell the client to remove what it holds.

## Fits when
- Events contain data that not every logged-in user may see
- Connections live longer than you accept for removing access

## Leave it out when
- All events are public
- Events carry only an id and the client reads the record through the normal, checked API. Then register the subscription, check it, and end it on removal, if ids and timing are not secret
- Reconnecting every few minutes is an acceptable limit: check on subscribe with short-lived tokens, and write the limit down

## Costs
- Delivery depends on access data; when it is unavailable, live updates stop
- Every path that changes access must announce it

## Special form of
- [Middleware](middleware.md): It checks each subscription, not only the connection.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Resumable Event Stream](resumable-event-stream.md), [Snapshot Then Subscribe](snapshot-then-subscribe.md), [WebSocket](websocket.md), [Offline-First Architecture](offline-first.md), [Atomic Read-Modify-Write](atomic-read-modify-write.md)
