# Read-Your-Writes Consistency

Make sure that after a user or job has written something, its own later reads include that write, even when reads are served from copies that lag behind.

Also called: Read-After-Write Consistency, Read-My-Writes, Session Consistency

## Seen in these pages
- [Read from database replicas without hiding a user's own changes](../read-replicas-without-stale-reads.md): Remember what a user, request or job has written, then read from the primary or from a replica that has reached that point.

## Problem
Replicas, caches, search indexes and read models are updated after the write is confirmed. The next request of the same user may read a copy that does not have the change. The saved comment is missing, a new record gives "not found", or a new role gives "no permission". Users repeat the action, and jobs process rows twice.

## How it works
Treat the guarantee as belonging to a session: a user, a client or a chain of jobs. When a write commits, record how far a copy must have progressed to include it, such as a log position, an event number or a row version. Carry that marker to every later read of the session. A read may use a copy only if the copy has reached the marker; otherwise wait briefly, try another copy or read from the source of truth. A missing marker means that nothing was written recently, but a marker that cannot be read means unknown, so use the source.

## Fits when
- A user saves something and the next page or API call reads it from a replica, cache, index or projection
- A job or service acts on a record that the caller has just written

## Leave it out when
- All reads already use the source; the guarantee is then built in
- The screen can simply show the values returned by the write; this is enough if nothing else reads them soon
- Every reader must see every committed write, or a read decides a write; read the source, with a lock or version check if needed

## Costs
- Every read path has to receive the marker, including jobs and calls between services
- When copies lag, traffic moves to the source just when it may be busy

## Instead of it
- [Read Replica](read-replica.md): Reads may be slightly old.

## Often used together in the pages
[Connection Pooling](connection-pooling.md), [Eventual Consistency](eventual-consistency.md), [Optimistic Concurrency Control](optimistic-concurrency-control.md), [Pessimistic Locking](pessimistic-locking.md), [Read Replica](read-replica.md), [Health Check](health-check.md)
