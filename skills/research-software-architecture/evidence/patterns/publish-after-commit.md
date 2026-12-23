# Publish After Commit

Send an event or start a job only after the database transaction that caused it has committed, so nobody acts on a change that was rolled back or is not visible yet.

Also called: After-Commit Hook, On-Commit Callback, Transaction-Bound Event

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
