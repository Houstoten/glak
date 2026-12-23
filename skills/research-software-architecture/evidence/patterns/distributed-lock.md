# Distributed Lock

Let one process at a time work on a shared resource across machines, using an expiring lock from a shared store and a fencing token that the resource checks.

Also called: Distributed Mutex, Lease Lock, Lock Service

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
