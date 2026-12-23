# Cache Stampede Prevention

When a hot cache entry is missing or about to expire, let a small, fixed number of callers rebuild it while the others wait briefly or use a recent value.

Also called: Dogpile Prevention, Thundering Herd Protection for Caches, Single-Flight Cache Fill

## Seen in these pages
- [Cache expensive reads without leaving stale data behind after a write](../cache-with-safe-invalidation.md): After a purge or expiry of a hot key, let one caller rebuild while the others reuse a recent value or wait briefly.

## Problem
A cache hides how expensive a value is. When a popular entry expires, is purged or is lost in a restart, every request that arrives during the rebuild also misses and starts the same work. At 100 requests per second and a 3 second rebuild, that is about 300 rebuilds of one value.

## How it works
Combine the smallest set of measures that bounds the load. In each process, share one in-flight load per key. If there are many processes, add a short rebuild lease in the shared cache, so that one of them rebuilds. Decide what the losers do: use the previous value if policy allows it, or wait with a deadline and check the cache again. For steadily hot keys, refresh before expiry, so that requests rarely find the key missing: each reader refreshes with a probability that rises as expiry approaches, scaled by how long the rebuild takes.

## Fits when
- Single keys receive many requests within the time one rebuild takes
- Rebuilds are expensive, slow or billed, such as reports, rendered pages or model calls
- Hot keys are purged on write, or the whole cache can be lost at once

## Leave it out when
- Request rate multiplied by rebuild time is about one or less for every key
- The rebuild is cheap and the source can take the full request rate
- Many different keys are missing but none is hot; limit source concurrency and warm the cache instead

## Costs
- A slow or failing rebuild now affects every waiter
- Shared results can leak data or return old data if the flight key is too broad

## Needs
- [Caching](caching.md): Store copies of frequently accessed data in fast-access memory to reduce latency, decrease backend load, and improve throughput for read-heavy workloads.

## Often used together in the pages
[Distributed Cache](distributed-cache.md), [Cache-Aside](cache-aside.md), [Read Replica](read-replica.md), [Outbox Pattern](outbox.md), [Publish-Subscribe](publish-subscribe.md), [Cache Invalidation](cache-invalidation.md)
