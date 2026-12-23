# Caching

Store copies of frequently accessed data in fast-access memory to reduce latency, decrease backend load, and improve throughput for read-heavy workloads.

Also called: Application Caching, Data Caching, Cache Layer, In-Memory Caching

## Seen in these pages
- [Build a single-page app, render pages on a server, or build static pages](../choose-where-pages-are-rendered.md): Lets one rendered page serve many visitors. Personal pages must stay out of a shared cache.
- [Make a web application load faster and keep it fast](../cut-load-time-and-bundle-size.md): Lets the browser keep files with a content hash in their name for a year. The HTML that names them is always checked again.
- [Show reports and dashboards without slowing the live application](../reports-without-slowing-the-live-app.md): Keeps a finished report for a short time, so that ten viewers cause one calculation. The key holds everything that changes the answer, also the rights of the viewer.
- [Roll out features gradually](../roll-out-features-gradually.md): Keeps flag rules close to the code for a short, known time, so checks do not flood the flag store.

## Problem
Applications that repeatedly fetch the same data from slow backend stores such as databases, remote APIs, or file systems experience high latency, excessive resource consumption, and poor scalability under load.

## How it works
Introduce a caching layer between the application and the data store. On read, check the cache first; if the data exists (cache hit), return it immediately. If absent (cache miss), fetch from the origin, store a copy in the cache, and return it. On write, coordinate between the cache and the data store using one of five core strategies. Cache-aside (lazy loading) has the application manage cache explicitly, checking on reads and invalidating on writes. Read-through delegates miss handling to the cache layer itself, abstracting the backing store from the application.

## Fits when
- Read-heavy workloads where the same data is accessed repeatedly (product catalogs, user profiles, configuration, reference tables)
- Data that changes infrequently relative to how often it is read
- Expensive computations whose results can be reused (aggregations, rendered views, serialized responses)
- High-latency data sources (remote APIs, cross-region database replicas) where local caching reduces round-trip time

## Leave it out when
- Data that is highly sensitive or security-critical and should not persist outside the primary store
- Data that changes on every access or is unique per request with no reuse opportunity
- Random-access patterns over a very large keyspace with no locality where cache miss rate would be very high
- Write-heavy workloads where the cost of cache invalidation outweighs the benefit of cached reads

## Costs
- Cached data can become outdated when the source changes, leading to incorrect or inconsistent responses unless invalidation is carefully managed
- Cache invalidation is fundamentally difficult, requiring careful coordination between data sources and cache entries across all write paths
- An empty cache after restart or deployment causes a burst of cache misses that can overwhelm the data store (cold start problem)
- Caching requires additional memory resources; over-caching leads to excessive memory consumption and increased infrastructure costs

## Instead of it
- [Horizontal Scaling](horizontal-scaling.md): Handle more load by running more identical copies of the application behind a load balancer, instead of moving it to a bigger machine.

## Needs
- [Cache Invalidation](cache-invalidation.md): Every cache needs a rule that says when a value is too old.

## Often used together in the pages
[Server-Side Rendering (SSR)](server-side-rendering.md), [Client-Side Rendering](client-side-rendering.md), [Jamstack](jamstack.md), [React Server Components](react-server-components.md), [Static Site Generation (SSG)](static-site-generation.md), [CI/CD Pipeline](ci-cd-pipeline.md)
