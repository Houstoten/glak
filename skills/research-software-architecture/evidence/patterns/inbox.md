# Inbox

Save each incoming message in your own database under its unique id before confirming it, so that it is neither lost nor applied twice.

Also called: Transactional Inbox, Inbox Table, Processed Messages Table

## Seen in these pages
- [Accept webhooks from another company without losing, faking or repeating them](../receive-webhooks-safely.md): Saves the verified request, with its provider event id, before replying 2xx. Processing reads from this table. Needed when your queue can lose jobs. With a durable queue, keeping the handled event ids is enough.

## Problem
A sender stops retrying once you confirm a message. If you confirm first and work later, a crash loses it. If you do all the work first, a slow step makes the sender time out and send it again, perhaps while the first copy is still running.

## How it works
Keep a table whose primary key is the source and the sender's message id. There are two forms. In the store-first form, insert the raw message, commit, confirm, and let a worker process the row later. In the short form, insert the id and make the business change in one transaction, then confirm. In both, the change to your data and the mark that the message is done commit together, and a repeated id is confirmed without doing the work again. Use the store-first form when the sender has a short timeout or few retries, as with webhooks.

## Fits when
- An outside system calls you and may not send the message again after a 2xx reply
- A consumer changes a database and receives messages at least once

## Leave it out when
- The change is naturally repeatable, such as storing the latest version of a record; a version check is enough
- A durable broker already holds the message until you confirm it, and the work is quick; use only the short form
- The message only says "something changed" and you refresh the data on a schedule anyway

## Costs
- Confirmed messages can fail later without the sender knowing, so you need your own alert
- Raw messages may hold personal data or secrets and need access rules and deletion
- Processing order is not arrival order once there are retries or several workers

## Instead of it
- [Idempotent Operations](idempotent-operations.md): Doing the work twice gives the same result by itself.

## Special form of
- [Idempotent Operations](idempotent-operations.md): It remembers which messages were handled.

## Often used together in the pages
[Distributed Lock](distributed-lock.md), [Heartbeat and Lease](heartbeat-lease.md), [Retry](retry.md), [Pessimistic Locking](pessimistic-locking.md), [Reconciliation](reconciliation.md), [Finite State Machine](finite-state-machine.md)
