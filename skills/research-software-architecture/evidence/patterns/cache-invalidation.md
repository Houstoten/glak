# Cache Invalidation

After a committed change, make every cached copy built from the old data unusable, and stop slow cache fills from putting that old data back.

Also called: Cache Purging, Cache Busting, Stale Set Prevention

## Seen in these pages
- [Choose where frontend state lives, and whether you need a state library](../choose-where-frontend-state-lives.md): Marks copies as old after a change, so that they are loaded again.
- [Cache expensive reads without leaving stale data behind after a write](../cache-with-safe-invalidation.md): Every write path purges, or moves to a new generation of, each key built from the changed rows, and does so once the change is committed or about to commit. It also stops late fills. Reject or isolate a fill that started from data older than the purge, using a short tombstone, a generation number in the key, or a lease token. Generations and leases order fills against purges, but a fill that starts after the purge must also read a source that has the write.
- [Delete everything about a user or customer, in every store, and be able to show it](../delete-a-users-data-completely.md): Removes cached copies of the user's data and of the counters it changed.
- [Sell in more countries, currencies and languages](../sell-in-more-countries.md): Keeps saved pages apart by market and language, so a visitor never sees the price of another country.

## Problem
A cache does not know when its source changes. A write path that forgets one derived key leaves a list or a count wrong while the detail page is right. Deleting every key is still not enough. A reader can miss, load the old row and pause; the writer commits and deletes the key; then the reader stores the old row.

## How it works
Commit the change, then purge every key derived from it, and keep a TTL as the backstop for a lost purge. Make storing a fill conditional, so that a purge defeats every fill that started before it. There are three ways. Tombstone: the purge replaces the value with a short-lived marker, and fills may not overwrite it. This is safe only while the marker outlives replica lag plus the longest fill. Generation: a value that changes on each purge is part of the cache key; the reader notes it before reading the source, so a late fill lands under a key that nobody reads.

## Fits when
- An old value that survives a change causes harm or confusion, for example in roles, settings, prices or published content
- Data is read far more often than it changes, and the changes pass through code or a log that you control

## Leave it out when
- The staleness that a short TTL gives is acceptable; use the TTL alone
- The key can contain a content hash or revision that readers already know; a change then simply uses a new key
- A decision must never use old data, such as a payment or a final permission check; read the source

## Costs
- Every new write path and every new cached view must be added to the purge rules
- Readers can still see the old value between commit and purge

## Instead of it
- [Content-Addressable Storage](content-addressable-storage.md): Name each stored blob by a cryptographic hash of its bytes, so that a name always means the same content, equal content is stored once, and every reader can check it.
- [Write-Through Cache](write-through-cache.md): Synchronously write every data mutation to both the cache and the backing store so the cache always holds the latest committed state, trading write latency for guaranteed read consistency.

## Needs
- [Caching](caching.md): Store copies of frequently accessed data in fast-access memory to reduce latency, decrease backend load, and improve throughput for read-heavy workloads.

## Often used together in the pages
[Outbox Pattern](outbox.md), [Optimistic UI Updates](optimistic-ui-updates.md), [Component-Based Architecture](component-based-architecture.md), [Redux (Centralized Store)](redux.md), [Unidirectional Data Flow](unidirectional-data-flow.md), [Stale-While-Revalidate](stale-while-revalidate.md)
