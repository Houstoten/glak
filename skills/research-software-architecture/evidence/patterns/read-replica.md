# Read Replica

Serve reads that tolerate some delay from copies of the primary database, while all writes and freshness-critical reads stay on the primary.

Also called: Read/Write Splitting, Primary-Replica Reads, Hot Standby Reads

## Seen in these pages
- [Keep all data in one relational database, or move some of it to a different kind of store](../choose-where-to-store-data.md): A copy of the same database for reports and heavy reading. Try it before a different kind of store.
- [Choose how application data reaches a warehouse for reports](../move-app-data-to-a-warehouse.md): Runs reports on a copy, away from user requests.
- [Back up data and prove that you can restore it](../back-up-and-prove-you-can-restore.md): Keeps the service running when one server fails. It repeats a wrong delete within seconds, so it does not replace a backup.
- [Cache expensive reads without leaving stale data behind after a write](../cache-with-safe-invalidation.md): If fills read from replicas, their lag decides how long a purge must hold off new values. Otherwise fills must read the primary.
- [Let clients page through a large, changing list](../paginate-large-lists.md): Runs the count of all rows, which is slow and may be slightly old, away from the main database.
- [Read from database replicas without hiding a user's own changes](../read-replicas-without-stale-reads.md): Serve reads from asynchronous copies. Writes, locks, transactions and reads that decide a write stay on the primary.
- [Show reports and dashboards without slowing the live application](../reports-without-slowing-the-live-app.md): Moves report queries to a copy of the database. The copy is a little behind. See read-replicas-without-stale-reads.

## Problem
In a read-heavy system, queries use up the CPU, memory and connections of the one database that must also accept every write. Long reports compete with user requests, and a larger machine only postpones the limit. Most of these reads could be served from a copy, but a copy that follows the primary asynchronously is always somewhat behind.

## How it works
Stream the primary's changes to one or more read-only servers. Send every write, every transaction that writes and every read that feeds a write to the primary. Send other reads to a replica according to how fresh each must be, chosen by the caller rather than guessed from the SQL. For read-your-writes, remember the primary's log position after a user's commit and use a replica only once it has replayed that position; otherwise wait briefly or use the primary. A simpler form keeps the user on the primary for a fixed time after a write, which is only correct while lag stays below that time.

## Fits when
- Reads dominate, and the primary is limited by read load after queries and indexes have been tuned
- Many reads tolerate a known delay, such as search pages, dashboards, exports and public content
- Reporting queries need isolation from transactional traffic

## Leave it out when
- Writes are the limit; replicas do not add write capacity
- Most reads check an invariant before a write, such as balance, stock or permission checks
- A few hot keys cause the load; a cache is cheaper
- The main goal is recovery from deleted or corrupted data; use backups with point-in-time recovery

## Costs
- Application code has to know which reads may be stale
- Write capacity does not grow; each replica also has to apply the full write stream
- A replica copies mistakes as faithfully as good data, so it does not replace backups
- Queries on a replica can be cancelled when they conflict with changes being replayed

## Instead of it
- [Read-Your-Writes Consistency](read-your-writes-consistency.md): People must see their own change at once.
- [Data Warehouse](data-warehouse.md): Bring data from several systems into one separate database built for large analytical queries, so reports agree with each other and do not slow down the applications.
- [Cache-Aside](cache-aside.md): Reduce data store load and read latency by having the application check a cache before querying the persistent store, populating the cache on misses and invalidating it on writes.
- [CQRS](cqrs.md): Separate read and write operations into distinct models, allowing each to be optimized, scaled, and evolved independently.

## Often used together in the pages
[Reconciliation](reconciliation.md), [Outbox Pattern](outbox.md), [Cache-Aside](cache-aside.md), [Change Data Capture (CDC)](change-data-capture.md), [Data Warehouse](data-warehouse.md), [Denormalization](denormalization.md)
