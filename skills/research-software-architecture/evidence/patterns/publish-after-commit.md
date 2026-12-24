# Publish After Commit

Send an event or start a job only after the database transaction that caused it has committed, so nobody acts on a change that was rolled back or is not visible yet.

Also called: After-Commit Hook, On-Commit Callback, Transaction-Bound Event

## Seen in these pages
- [Let parts of one application call each other directly, or through events](../direct-calls-or-events.md): Sends the event only when the change is saved, so that nobody reacts to a change that was undone.
- [Convert uploaded videos and deliver them](../convert-and-deliver-video.md): Shows a quality to viewers only when all its files are complete and checked.
- [Keep a search index in step with the database without losing or reversing changes](../keep-search-in-sync-with-the-database.md): Wakes the worker only once the change is visible. It is a hint and can be lost, so it does not replace the outbox.
- [Tell people about events without flooding them](../notify-people-without-flooding-them.md): Starts the notification work only after the event is saved, so nobody is told about something that was rolled back.
- [Take a payment or order and reliably tell other services](../pay-and-notify.md): Sends the event in a callback after the commit, as Saleor does. It prevents early events but loses them in a crash, so use it only for events that you can afford to lose.
- [Show changes in open browser tabs at once, without gaps after a lost connection](../push-live-updates-to-browsers.md): Sends the event only after the database transaction commits.

## Problem
Code inside a transaction saves a record and at once publishes an event, queues a job or clears a cache. If the transaction then fails, other people have seen a change that never happened. Even if it succeeds, a fast receiver may read the database before the commit, find the old record or none, and fail or put old data back into a cache.

## How it works
During the transaction, only register what to send. The transaction manager sends it after a successful commit and drops it on rollback. Most frameworks have a hook for this. Build the event inside the transaction, with the record's id and new version, and keep the sending step short. This gives an at-most-once message: a crash, or a broker failure, between commit and send loses it, and no error in the database shows that. Use the pattern only when a lost message is repaired in another way, such as a reload, an expiry time or a scheduled comparison.

## Fits when
- Live updates to open browser tabs, where a tab can load the full state again
- Cache invalidation backed by an expiry time
- Starting a job that a later scan would also find

## Leave it out when
- A lost message means lost money, a missing order or a customer who is never told; use outbox
- The job queue is a table in the same database; insert the job in the transaction instead
- There is one statement and no surrounding transaction; run it, then publish on the next line

## Costs
- A crash or broker failure after the commit loses the message silently
- Hooks run outside the transaction, so their failure cannot undo the change
- Two transactions can publish in the opposite order to their commits

## Instead of it
- [Outbox Pattern](outbox.md): Guarantee atomic publication of domain events by writing outbound messages to a database outbox table within the same transaction as business data.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Outbox Pattern](outbox.md), [Retry](retry.md), [Heartbeat and Lease](heartbeat-lease.md), [Timeout](timeout.md), [Task Queues](task-queues.md)
