# Materialized View

Pre-compute and persist query results as read-optimized data structures so that complex joins, aggregations, or cross-service queries resolve instantly without re-executing at read time.

Also called: Read Model Projection, Precomputed View, Query Projection

## Seen in these pages
- [Share one database, or let each part own its data](../share-a-database-or-own-the-data.md): Holds a ready-made copy for reading, shaped for the part that reads.
- [Find out why a page or query is slow and cut database calls](../find-and-fix-slow-queries.md): Stores the result of a heavy summary and refreshes it on a schedule, when a delay is acceptable.
- [Show reports and dashboards without slowing the live application](../reports-without-slowing-the-live-app.md): Stores prepared totals, for example one row for each customer and day, so a report reads hundreds of rows and not millions.

## Problem
When data is stored in formats optimized for writes — normalized relational tables, append-only event stores, document aggregates, or separate microservice databases — read queries must perform expensive joins, aggregations, or cross-boundary composition at runtime.

## How it works
Generate pre-populated, read-optimized views by transforming and denormalizing source records into structures tailored for specific queries or query families. The materialized view is a disposable, rebuildable projection — never updated directly by application code, only refreshed from its source data. Refresh strategies include event-driven (subscribing to domain events or change data capture feeds for near-real-time updates), scheduled (periodic batch rebuild on a timer), and on-commit (triggered synchronously when source data changes).

## Fits when
- Data is difficult to query directly due to normalization, semi-structured format, or distribution across services
- Read-heavy workloads where the vast majority of operations are queries not writes
- Cross-service queries in microservices where direct database joins are impossible
- Dashboard and reporting scenarios requiring aggregated data from multiple sources

## Leave it out when
- Source data is simple and easy to query directly without joins or transformations
- Source data changes very rapidly making refresh overhead exceed the performance benefit
- Strong consistency is non-negotiable and eventual consistency lag is unacceptable
- API composition with simple service aggregation is sufficient for the query needs

## Costs
- Introduces eventual consistency — views may not reflect the most recent writes until the next refresh cycle
- Adds operational complexity with separate view databases, projection logic, refresh scheduling, and lag monitoring
- Consumes additional storage for denormalized copies of source data, multiplied by the number of views
- Refresh overhead can be significant if source data changes rapidly, creating a tension between freshness and cost

## Instead of it
- [Cache-Aside](cache-aside.md): Reduce data store load and read latency by having the application check a cache before querying the persistent store, populating the cache on misses and invalidating it on writes.
- [Denormalization](denormalization.md): Store a copy or a precomputed result next to the row that needs it, so that a frequent read avoids joins and counts, and accept the work of keeping the copy correct.
- [ETL (Extract-Transform-Load)](etl.md): Move data from heterogeneous sources into a unified destination by extracting raw data, transforming it in an intermediate layer, and loading curated results into an analytical store.
- [Write-Through Cache](write-through-cache.md): Synchronously write every data mutation to both the cache and the backing store so the cache always holds the latest committed state, trading write latency for guaranteed read consistency.
- [Read-Through Cache](read-through-cache.md): Delegate data retrieval on cache misses to the cache itself via a loader component, so the application always reads from the cache without managing population logic.
- [CQRS](cqrs.md): Separate read and write operations into distinct models, allowing each to be optimized, scaled, and evolved independently.

## Special form of
- [Caching](caching.md): Store copies of frequently accessed data in fast-access memory to reduce latency, decrease backend load, and improve throughput for read-heavy workloads.

## Often used together in the pages
[Timeout](timeout.md), [Composite Index](composite-index.md), [Bounded Context](bounded-context.md), [Database per Service](database-per-service.md), [Modular Monolith](modular-monolith.md), [Saga](saga.md)
