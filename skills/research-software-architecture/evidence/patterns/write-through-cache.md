# Write-Through Cache

Synchronously write every data mutation to both the cache and the backing store so the cache always holds the latest committed state, trading write latency for guaranteed read consistency.

Also called: Inline Write Cache, Synchronous Write Cache, Store-Through Cache

## In a real project: hashicorp/vault
HashiCorp Vault, a server that stores secrets. The code is the cache between Vault and its storage.

- What it does: A write goes to the storage first. Only if that succeeds is the value put in the memory cache, and both steps happen under a lock for the key.
- Limits: The cache belongs to one process, so other nodes must be told when a value changes. A few paths for which this does not work are never cached.
- Storage first, cache second, under one lock. A failed write leaves the cache as it was. https://github.com/hashicorp/vault/blob/8daa387cc473/sdk/physical/cache.go#L168-L178
- Data that changes without the cache of another node being told is read from storage every time. https://github.com/hashicorp/vault/blob/8daa387cc473/sdk/physical/cache.go#L46-L52
- 2016-10-25 (issue): "Subsequent "vault read" commands will return the secret as if the write succeeded." An early version cached the value even when the storage had refused it. The cache must be changed only after a successful write. https://github.com/hashicorp/vault/issues/2028

## Problem
Applications that cache data for read performance risk serving stale values when the cache and the persistent store drift apart. Invalidation-based strategies like cache-aside leave windows where a read after a write can miss the cache and hit the database, or worse, return data that was invalidated a moment too late.

## How it works
Position the cache as a transparent write-side intermediary between the application and the database. On every write the application sends the mutation to the cache layer, which persists the data to the backing store synchronously before acknowledging the operation. Because the cache is updated in the same synchronous path as the database, any subsequent read from the cache is guaranteed to reflect the latest write. Reads always resolve from the cache first, falling back to the database only on cold starts or evictions.

## Fits when
- Read-heavy workloads where every read must return the latest committed data without staleness
- Financial systems where account balances or transaction ledgers must be consistent across cache and database
- Inventory or reservation systems where a stale count could cause overselling
- Session stores or user preference services where read-after-write consistency is expected

## Leave it out when
- Write-heavy workloads where synchronous persistence creates unacceptable latency
- High-throughput ingestion pipelines that benefit from asynchronous batched writes
- Cost-sensitive environments where caching all written data inflates memory costs unnecessarily
- Systems that tolerate eventual consistency and prefer the simplicity of cache-aside with invalidation

## Costs
- Every write incurs the latency of two synchronous hops — cache update followed by database persist
- Cache may accumulate entries that are written but never read wasting memory on infrequently accessed data
- Database remains the write bottleneck since every cache put maps directly to a synchronous database operation
- Cache becomes a single point of failure on the write path — cache unavailability blocks writes

## Instead of it
- [Cache Invalidation](cache-invalidation.md): When several servers write, delete the cached value after the write instead of replacing it, so that two writers cannot leave the older value behind.
- [Cache-Aside](cache-aside.md): Reduce data store load and read latency by having the application check a cache before querying the persistent store, populating the cache on misses and invalidating it on writes.
- [Change Data Capture (CDC)](change-data-capture.md): Capture row-level database mutations from the transaction log and propagate them as an ordered event stream to downstream consumers in near real-time, eliminating dual-write hazards and batch ETL latency.
- [Materialized View](materialized-view.md): Pre-compute and persist query results as read-optimized data structures so that complex joins, aggregations, or cross-service queries resolve instantly without re-executing at read time.

## Special form of
- [Caching](caching.md): Store copies of frequently accessed data in fast-access memory to reduce latency, decrease backend load, and improve throughput for read-heavy workloads.
