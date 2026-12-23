# Pessimistic Locking

Lock data before reading it for a change, so that competing transactions wait or fail at once instead of overwriting each other or redoing finished work.

Also called: Pessimistic Concurrency Control, SELECT FOR UPDATE, Row Locking

## Seen in these pages
- [Fill or copy a large live table safely](../backfill-a-large-table.md): Hold the source rows still while a batch copies them, so an edit or delete cannot fall between the read and the write. Not needed when the batch reads a consistent snapshot and replays the log from that point, as Vitess does.
- [Tell people about events without flooding them](../notify-people-without-flooding-them.md): Locks the rows of a due bundle, so that two workers do not build the same message.
- [Take a payment or order and reliably tell other services](../pay-and-notify.md): Lets one worker at a time change a payment, and re-reads its status after taking the lock. A conditional update (optimistic-concurrency-control) is an equal substitute.
- [Stop two users from booking the same thing or overwriting each other's changes](../prevent-double-booking-and-lost-edits.md): Makes others wait while one transaction checks what is free and takes it. Needed when the limit is a count or a sum that no constraint can express.
- [Read from database replicas without hiding a user's own changes](../read-replicas-without-stale-reads.md): Lock the row on the primary while a decision is made from it, when other users can change it. A version check (optimistic-concurrency-control) is the alternative.
- [Accept webhooks from another company without losing, faking or repeating them](../receive-webhooks-safely.md): Changes one payment or order at a time, and reads its status after taking the lock. A conditional update (optimistic-concurrency-control) is an equal substitute.
- [Run a scheduled job once when several servers are up](../scheduled-jobs-across-servers.md): Locks the rows of due schedules, so that several schedulers share the work. Airflow does this and skips rows that another scheduler holds.
- [Change a live database schema without stopping the application](../zero-downtime-schema-change.md): Lock a source row and read it again while the backfill copies it, so a live edit cannot slip in between. A conditional update that checks the old value also works.

## Problem
Two transactions read the same row, each decides on a new value from what it read, and the second write erases the first. A balance goes negative or a seat is sold twice, although each transaction was correct alone. A version check at the end detects the conflict, but on heavily contended rows most attempts then fail and repeat all their work.

## How it works
Inside a short transaction, take a lock on the rows that the decision depends on and read them in the same statement, for example with SELECT ... FOR UPDATE. Check the rule against the values returned under the lock, write, and commit, which releases the lock. Take locks on several rows in one fixed order, limit how long to wait, and retry the whole transaction if the database reports a deadlock or lock timeout. Choose what happens on contention: wait, fail at once with NOWAIT, or pass over locked rows with SKIP LOCKED when any free row will do, as in a job table.

## Fits when
- Conflicts on the same rows are frequent and the transaction is short
- A decision depends on several rows in one database that must not change until commit
- Repeating the work after a late conflict is expensive
- Workers claim jobs from a table and may take any job that is free

## Leave it out when
- Conflicts are rare or reads dominate; use a version check
- One atomic statement is enough, such as UPDATE ... SET qty = qty - 1 WHERE qty >= 1
- The lock would be held during a remote call or while a person thinks
- The rule is about uniqueness; use a unique constraint

## Costs
- Throughput on a hot row is limited to one transaction at a time
- Transactions that lock in different orders deadlock, and one of them is aborted
- Waiting transactions occupy connections and can exhaust the pool for unrelated requests
- Protection is cooperative; code that reads without a lock and then writes a computed value still loses updates

## Instead of it
- [Optimistic Concurrency Control](optimistic-concurrency-control.md): Conflicts are rare, or a person edits for minutes.
- [Distributed Lock](distributed-lock.md): Let one process at a time work on a shared resource across machines, using an expiring lock from a shared store and a fencing token that the resource checks.
- [Heartbeat and Lease](heartbeat-lease.md): Give a process a claim that ends by itself unless the process keeps renewing it, so that work held by a crashed or unreachable process becomes free again.
- [Atomic Read-Modify-Write](atomic-read-modify-write.md): Send the store one operation that reads the current value, decides and writes the result as a single step, so concurrent callers cannot act on the same old value.
- [Operational Transformation](operational-transformation.md): Let several people edit one document at once by adjusting each change to the changes accepted before it, in an order that a server decides.

## Does not go with
- [Offline-First Architecture](offline-first.md): Treat the local device as the primary data source, guaranteeing application functionality during network unavailability and synchronizing changes with remote services when connectivity resumes.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Reconciliation](reconciliation.md), [Retry](retry.md), [Task Queues](task-queues.md), [Distributed Lock](distributed-lock.md), [Scheduled Jobs](scheduled-jobs.md)
