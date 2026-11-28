# Cache-Aside

Reduce data store load and read latency by having the application check a cache before querying the persistent store, populating the cache on misses and invalidating it on writes.

Also called: Lazy Loading Cache, Look-Aside Cache, Demand-Loaded Cache

## Problem
Applications that repeatedly read the same data from a persistent store suffer from high latency and excessive load on the data store. Every read request hits the origin, creating unnecessary round-trips that degrade response times and limit throughput.

## How it works
Place the cache alongside the data store rather than inline with it, making the application responsible for orchestrating reads and writes between the two. On reads, the application checks the cache using a deterministic key; on a hit it returns the cached value directly, and on a miss it fetches from the data store, writes the result into the cache with a time-to-live, then returns the value. On writes, the application updates the data store first and then invalidates the corresponding cache entry so the next read repopulates the cache with fresh data.

## Fits when
- Read-heavy workloads where the same data is accessed repeatedly with a high read-to-write ratio
- Data that tolerates eventual consistency such as product catalogs user profiles configuration or reference data
- Systems with unpredictable resource demand where lazy loading adapts to actual access patterns
- Environments where the cache does not provide native read-through or write-through operations

## Leave it out when
- Data requiring strong read-after-write consistency such as financial balances or inventory reservations
- Write-heavy workloads where data changes faster than it is read causing constant invalidation with no reuse
- Static data sets that fit entirely in cache and should be primed on startup without expiration
- Sensitive or security-critical data where caching introduces unacceptable exposure risk in shared caches

## Costs
- Provides eventual consistency only with a small window of staleness between data store update and cache invalidation
- Exposes the data store to stampede risk when a popular key expires and many concurrent readers miss simultaneously
- Incurs cold-start latency on the first request for each key because the cache is populated lazily
- Offers no transactional guarantee across cache and data store so a crash between write and invalidation leaves stale data until TTL expires
