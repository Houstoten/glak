# Polling Publisher

Move messages from an outbox table to a broker with a loop that reads unsent rows, sends them, and removes each row only after the broker has confirmed it.

Also called: Outbox Poller, Polling Outbox Relay

## Seen in these pages
- [Keep a search index in step with the database without losing or reversing changes](../keep-search-in-sync-with-the-database.md): Reads waiting outbox rows at start and on a timer, and removes them only after the index confirms. Needed with an outbox, not with change-data-capture.
- [Take a payment or order and reliably tell other services](../pay-and-notify.md): The relay reads unsent outbox rows, publishes them, and marks each one sent only after confirmation.

## Problem
An outbox saves messages safely, but something must send them. A simple loop works in a demo and fails under load: it skips rows whose transactions commit late, sends the same rows from two instances, reverses two changes to one record, forgets rows that the broker refused, or stops completely at one bad row.

## How it works
Run a loop that selects unsent rows from the primary database, publishes them, waits for the broker's confirmation for each message, and then deletes or marks those rows. A crash between confirmation and delete sends the message again, so the message id must be the row's id and receivers must ignore repeats. Find work by its unsent state, never by "id greater than the last one I saw". If order matters, promise it only per key, such as one order or customer, and send only the oldest unsent row of each key. After a full batch, read again at once; after an empty one, wait.

## Fits when
- You have an outbox, and a delay of a fraction of a second to a few seconds is fine
- You cannot or do not want to operate change data capture

## Leave it out when
- The outbox is so busy that polling loads the primary database; use change-data-capture
- The consumer can read the table itself; it then needs no broker or publisher
- A library in use already has this loop, such as MassTransit or Eventuate Tram; configure it instead

## Costs
- Adds a delay of up to one polling interval
- Can send a message more than once
- Constant inserts and deletes make the table and its indexes grow without regular cleanup

## Instead of it
- [Change Data Capture (CDC)](change-data-capture.md): Take that when polling loads the database too much or other tables must be followed too.

## Needs
- [Outbox Pattern](outbox.md): The loop only moves rows. The outbox makes sure that a row exists for each committed change.

## Often used together in the pages
[Retry](retry.md), [Reconciliation](reconciliation.md), [Dead Letter Queue](dead-letter-queue.md), [Idempotent Operations](idempotent-operations.md), [Outbox Pattern](outbox.md), [Publish After Commit](publish-after-commit.md)
