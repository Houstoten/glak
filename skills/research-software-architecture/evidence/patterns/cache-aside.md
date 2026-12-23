# Cache-Aside

Reduce data store load and read latency by having the application check a cache before querying the persistent store, populating the cache on misses and invalidating it on writes.

Also called: Lazy Loading Cache, Look-Aside Cache, Demand-Loaded Cache

## Seen in these pages
- [Keep all data in one relational database, or move some of it to a different kind of store](../choose-where-to-store-data.md): Keeps temporary copies in a fast store. Losing them must be harmless.
- [Cache expensive reads without leaving stale data behind after a write](../cache-with-safe-invalidation.md): Read the cache first, load from the source on a miss, then store the result with a TTL. The TTL is the backstop for a lost purge.
- [Find out why a page or query is slow and cut database calls](../find-and-fix-slow-queries.md): Keeps a result that is expensive even with a good query, is read often, and may be a little old.
- [Keep each customer's data separate in one shared application](../isolate-customer-data.md): If results are cached, build the key from the tenant and every row filter that shaped the result.
- [Control what each user can do with roles](../role-based-permissions.md): Cache a user's resolved permissions for a short time, and clear them after a grant or removal commits.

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

## Instead of it
- [Memoization](memoization.md): Cache the return values of pure functions keyed by their input arguments so repeated calls with identical inputs return instantly without recomputation.
- [Materialized View](materialized-view.md): Pre-compute and persist query results as read-optimized data structures so that complex joins, aggregations, or cross-service queries resolve instantly without re-executing at read time.
- [Service Worker Caching](service-worker-caching.md): Intercept network requests via a browser-side programmable proxy to serve cached responses, enabling offline operation, faster load times, and per-resource caching strategies for web applications.
- [Write-Through Cache](write-through-cache.md): Synchronously write every data mutation to both the cache and the backing store so the cache always holds the latest committed state, trading write latency for guaranteed read consistency.
- [Read-Through Cache](read-through-cache.md): Delegate data retrieval on cache misses to the cache itself via a loader component, so the application always reads from the cache without managing population logic.
- [Read Replica](read-replica.md): Serve reads that tolerate some delay from copies of the primary database, while all writes and freshness-critical reads stay on the primary.

## Does not go with
- [Unit of Work](unit-of-work.md): Track all objects modified during a business transaction, coordinate persisting those changes as a single atomic operation, and detect concurrency conflicts from simultaneous writes.

## Often used together in the pages
[Read Replica](read-replica.md), [Outbox Pattern](outbox.md), [Request Batching](request-batching.md), [Middleware](middleware.md), [Fail Open or Fail Closed](fail-open-or-closed.md), [Role-Based Access Control (RBAC)](rbac.md)
