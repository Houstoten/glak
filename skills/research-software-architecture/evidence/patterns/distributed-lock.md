# Distributed Lock

Let one process at a time work on a shared resource across machines, using an expiring lock from a shared store and a fencing token that the resource checks.

Also called: Distributed Mutex, Lease Lock, Lock Service

## Seen in these pages
- [Fill or copy a large live table safely](../backfill-a-large-table.md): Stop two copies of the job from working on the same table.
- [Build pipeline steps that can run again and fill in past days](../build-pipeline-steps-that-can-run-again.md): Allows one writer at a time for a table or partition, also when a person starts a backfill during the nightly run.
- [Run a long workflow that survives crashes](../long-running-workflow-that-survives-crashes.md): Lets one server at a time decide about a workflow, to save work. Conductor uses it. It can expire too early, so the save must still be conditional.
- [Make a request safe to repeat](../make-a-request-safe-to-repeat.md): Makes a second attempt wait for the first for a short time, as Mastodon does. It needs the stored result as well, because the lock ends.
- [Organize infrastructure code for several environments](../organize-infrastructure-code.md): Lets one run at a time change a state. A second run waits or stops.
- [Accept webhooks from another company without losing, faking or repeating them](../receive-webhooks-safely.md): Lets one worker at a time handle a payment or cart when the work covers more than one database transaction. The lock can expire, so the status check is still needed.
- [Keep a running system matching its declared state](../reconcile-desired-state.md): Keeps two copies of the controller from repairing the same object, if you do not use one leader. Read the state again after taking the lock.
- [Run a scheduled job once when several servers are up](../scheduled-jobs-across-servers.md): Lets one server at a time do periodic work that has no fixed scheduled time. Grafana keeps this lock in the shared database.
- [Split data across servers and move it safely](../shard-and-rebalance.md): Stops two moves or switches of the same data from running at once. The work must stop safely if the lock is lost.

## Problem
Several instances of a service can start the same work or change the same external resource. An in-process mutex does not reach other machines, and a database row lock ends with its transaction and covers only that database. A lock in a shared store looks like a mutex but behaves differently: the holder can crash, pause or lose its network.

## How it works
Acquire a named lock with one atomic operation in a shared store. Record a unique owner and an expiry, and return a fencing token that increases every time the lock is granted. Renew the lock while work continues, and release it only if the caller still owns it. First decide what the lock is for. If it only avoids duplicate work, an occasional double run is acceptable and a simple expiring key is enough. If a double run would corrupt data, the lock alone is not enough: send the token with each write and have the resource reject any token lower than the highest it has seen.

## Fits when
- Several instances may start the same expensive job and only one run is wanted
- The guarded resource is outside the database that could lock it, such as a file, a device or a third-party API
- The resource can check a fencing token, or a rare double run is harmless

## Leave it out when
- All guarded data is in one database; use a transaction with a row lock, a unique constraint or a version check
- A double run is dangerous and the resource cannot check a token or an idempotency key
- The work can be partitioned so that each key has one owner, for example by queue partition
- The lock would be held while a person edits or approves something

## Costs
- The lock store becomes a dependency; when it is down, the guarded work stops or runs unguarded
- Without fencing, mutual exclusion depends on assumptions about pauses, network delay and clocks
- Each acquire, renewal and release adds a network round trip
- One hot lock name limits all guarded work to serial throughput

## Instead of it
- [Pessimistic Locking](pessimistic-locking.md): Lock data before reading it for a change, so that competing transactions wait or fail at once instead of overwriting each other or redoing finished work.
- [Optimistic Concurrency Control](optimistic-concurrency-control.md): Detect conflicting concurrent modifications at commit time by comparing version markers rather than holding locks, enabling lock-free read access and retrying only when stale writes are discovered.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Retry](retry.md), [Heartbeat and Lease](heartbeat-lease.md), [Reconciliation](reconciliation.md), [Pessimistic Locking](pessimistic-locking.md), [Reconciliation Loop](reconciliation-loop.md)
