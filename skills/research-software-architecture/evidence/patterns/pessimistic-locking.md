# Pessimistic Locking

Lock data before reading it for a change, so that competing transactions wait or fail at once instead of overwriting each other or redoing finished work.

Also called: Pessimistic Concurrency Control, SELECT FOR UPDATE, Row Locking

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
