# Atomic Read-Modify-Write

Send the store one operation that reads the current value, decides and writes the result as a single step, so concurrent callers cannot act on the same old value.

Also called: Atomic Update, Atomic Counter, Conditional Update, Server-Side Update

## Seen in these pages
- [Let several people edit the same document at the same time](../edit-one-document-together.md): Makes sure two saves of the same document cannot both start from the same old state and overwrite each other.
- [Make a request safe to repeat](../make-a-request-safe-to-repeat.md): Claims the key in one step, with an insert under a unique rule or "set if absent". Looking first and writing later lets two attempts through.
- [Stop two users from booking the same thing or overwriting each other's changes](../prevent-double-booking-and-lost-edits.md): Takes one from a stock counter in a single statement that also checks that something is left.
- [Rate-limit a public API](../rate-limit-a-public-api.md): Checks and updates the counter and its expiry in one indivisible step, for example a Redis Lua script. Without it, a few calls too many pass at the same moment. That is often acceptable for protection against abuse, but not for a paid quota.

## Problem
Code reads a value, computes a new one and writes it back. Two callers that read the same value both write a result based on it, and one change is lost, or both pass a limit that only one should pass. The gap also exists between two related writes: a crash after "add one" but before "set expiry" leaves a counter that never resets.

## How it works
Move the decision to where the data is. Express the change as one statement that the store runs atomically, such as an increment, an UPDATE whose WHERE clause holds the condition, a conditional put, or a short script. Put everything that must change together into it, including the expiry. Let it return what happened, meaning whether the change was made and the resulting value, and decide only from that reply. Do not read again to find out. The guarantee covers one operation on one store. If the reply is lost, the change may have been made, so a retry needs its own protection.

## Fits when
- Counters, quotas, stock, balances and rate limits that several callers change at once
- State changes with a condition, such as pending to paid, or "claim this if it is free"
- A value and its expiry, or a value and its flag, must change together

## Leave it out when
- The new value needs slow work, a call to another service or a person; use optimistic-concurrency-control
- The rule reads many rows; use a constraint, pessimistic-locking or a serializable transaction
- Only one thread in one process uses the value; an ordinary variable is enough
- The value is derived and may be late; count events afterwards in a batch

## Costs
- An increment is not idempotent, so a blind retry can count twice
- A long script blocks other work; in Redis it blocks the whole server
- Atomic does not mean durable. Redis replicates asynchronously, so a failover can lose confirmed updates; keep stock and money in a database
- Business rules end up in SQL or scripts, away from the domain code

## Instead of it
- [Optimistic Concurrency Control](optimistic-concurrency-control.md): The new value is worked out outside the database.
- [Pessimistic Locking](pessimistic-locking.md): Lock data before reading it for a change, so that competing transactions wait or fail at once instead of overwriting each other or redoing finished work.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Offline-First Architecture](offline-first.md), [Conflict-Free Replicated Data Type](crdt.md), [Operational Transformation](operational-transformation.md), [Soft Delete](soft-delete.md), [Optimistic UI Updates](optimistic-ui-updates.md)
