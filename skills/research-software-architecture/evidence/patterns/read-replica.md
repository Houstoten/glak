# Read Replica

Serve reads that tolerate some delay from copies of the primary database, while all writes and freshness-critical reads stay on the primary.

Also called: Read/Write Splitting, Primary-Replica Reads, Hot Standby Reads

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
