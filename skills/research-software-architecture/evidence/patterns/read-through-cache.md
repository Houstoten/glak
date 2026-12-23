# Read-Through Cache

Delegate data retrieval on cache misses to the cache itself via a loader component, so the application always reads from the cache without managing population logic.

Also called: Inline Cache, Cache-as-SoR Read, Transparent Cache Loading

## In a real project: distribution/distribution
The open-source container registry of the CNCF. It can also run as a cache in front of another registry.

- What it does: In proxy mode clients ask only this registry. On a miss it downloads the blob from the upstream registry, checks it, stores it and serves the stored copy.
- Limits: Blobs never change under their digest, so they need no invalidation. Tags can change, so for them the upstream is asked first and the local copy is only a fallback.
- Requests for the same missing blob wait for one download. The cache, not the client, fills itself. https://github.com/distribution/distribution/blob/ab0fcdad9a7f/registry/proxy/proxyblobstore.go#L150-L177
- For tags, which can change, the code asks the upstream first. https://github.com/distribution/distribution/blob/ab0fcdad9a7f/registry/proxy/proxytagservice.go#L20-L38
- 2015-09-20 (pull request, merged): "Concurrent requests for the same blob will not block, but only the first instance will be comitted locally." An early version let readers join a running download and had a race. This fix removed the joining, at the price of several downloads. https://github.com/distribution/distribution/pull/1006
- 2026-12-18 (commit): "Digest verification happened only when committing the cache entry, after the client had already received potentially incorrect content." Years later the blob is stored and checked first, and requests share one download again. Our reading: the first client now waits longer in return for safe content. https://github.com/distribution/distribution/commit/1d91de778d83

## Problem
Applications that cache frequently read data must handle the cache-miss path explicitly: check the cache, detect a miss, query the backing data store, populate the cache, and return the result. When this logic is implemented directly in the application, every service or module that reads data must duplicate the same check-fetch-populate sequence.

## How it works
Configure the cache with a loader component that knows how to retrieve data from the system-of-record. When the application requests a key, it calls the cache directly. On a hit the cached value is returned immediately. On a miss the cache invokes the configured loader to fetch the value from the backing store, stores the result locally with an appropriate time-to-live, and returns it to the caller. The application never contacts the data store for reads; it interacts only with the cache interface.

## Fits when
- Read-heavy workloads where the same data is accessed repeatedly with a high read-to-write ratio
- Systems that benefit from decoupling application code from cache management so business logic interacts only with a cache interface
- Distributed caching environments where multiple application nodes share a cache cluster and consistent loading behavior is required
- Applications with remote or high-latency data sources where transparent caching significantly reduces perceived latency

## Leave it out when
- Write-heavy workloads where data changes frequently making cached entries stale almost immediately after loading
- Scenarios requiring fine-grained control over exactly when and how data enters the cache such as pre-warming specific key ranges on deployment
- Environments where the cache provider does not support read-through natively forcing an application-level shim that negates the simplicity benefit
- Workloads with extremely high key cardinality and uniform access distribution yielding low hit rates and constant loader invocations

## Costs
- Incurs a cold-cache penalty on the first access for each key requiring three network round-trips (cache miss check, database fetch, cache populate)
- Risks serving stale data if the backing store is updated outside the cache and the cached entry has not yet expired
- Exposes the system to cache stampede when many entries expire simultaneously causing a burst of loader invocations against the data store
- Requires a cache provider that supports loader or store integration adding infrastructure complexity beyond a simple key-value store

## Instead of it
- [Cache-Aside](cache-aside.md): Reduce data store load and read latency by having the application check a cache before querying the persistent store, populating the cache on misses and invalidating it on writes.
- [Materialized View](materialized-view.md): Pre-compute and persist query results as read-optimized data structures so that complex joins, aggregations, or cross-service queries resolve instantly without re-executing at read time.
- [Memoization](memoization.md): Cache the return values of pure functions keyed by their input arguments so repeated calls with identical inputs return instantly without recomputation.

## Special form of
- [Caching](caching.md): Store copies of frequently accessed data in fast-access memory to reduce latency, decrease backend load, and improve throughput for read-heavy workloads.
- [Cache-Aside](cache-aside.md): Reduce data store load and read latency by having the application check a cache before querying the persistent store, populating the cache on misses and invalidating it on writes.
