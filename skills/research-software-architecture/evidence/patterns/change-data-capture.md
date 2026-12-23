# Change Data Capture (CDC)

Capture row-level database mutations from the transaction log and propagate them as an ordered event stream to downstream consumers in near real-time, eliminating dual-write hazards and batch ETL latency.

Also called: CDC, Log-Based Replication, Transaction Log Tailing, Incremental Data Capture

## Seen in these pages
- [Keep all data in one relational database, or move some of it to a different kind of store](../choose-where-to-store-data.md): Copies changes from the main database to a second store, so the application does not have to write twice.
- [Choose how application data reaches a warehouse for reports](../move-app-data-to-a-warehouse.md): Reads inserts, updates and deletes from the database log.
- [Share one database, or let each part own its data](../share-a-database-or-own-the-data.md): Feeds copies and reports from the database's own log of changes. It ties the reader to the table layout unless you publish a separate form.
- [Fill or copy a large live table safely](../backfill-a-large-table.md): Replay row changes from the database log when you cannot change every writer. It replaces dual-write.
- [Keep a search index in step with the database without losing or reversing changes](../keep-search-in-sync-with-the-database.md): Replaces the outbox by reading the database's own log. Useful when many programs write to the tables.
- [Split data across servers and move it safely](../shard-and-rebalance.md): Feeds changes from the old owner to the new one when the storage engine has no replication of its own.
- [Show who changed what, and undo it](../show-who-changed-what-and-undo-it.md): Reads changes from the database's own log, so it also sees raw SQL. It does not know the user unless the application saves that too.

## Problem
In distributed architectures, multiple systems need synchronized access to the same data -- analytics platforms, search indexes, caches, read replicas, and peer microservices.

## How it works
Read changes directly from the database's internal transaction log (WAL, binlog, redo log) rather than querying application tables. Every committed transaction is already recorded in the log, so CDC extracts a complete, ordered stream of mutations with negligible impact on production workloads. The architecture consists of three layers. First, a source connector reads the transaction log and converts each committed change into a structured change event containing the before-image, after-image, operation type, timestamp, and transaction ID.

## Fits when
- Multiple systems need synchronized near-real-time access to the same data
- Batch ETL latency is unacceptable for business requirements such as fraud detection or live dashboards
- Dual-write consistency hazards must be eliminated in a microservices architecture
- Complete change history including deletes is required for audit or regulatory compliance

## Leave it out when
- Single-database monolithic application with no downstream data consumers
- Batch processing windows satisfy all latency requirements and simplicity is preferred
- Data change volume is negligible and CDC infrastructure overhead is not justified
- Only inserts and updates matter and simple timestamp-based polling suffices

## Costs
- Eventual consistency between source and downstream systems with millisecond to second lag under normal conditions
- Infrastructure complexity requiring a source connector, streaming platform, schema registry, monitoring, and dead-letter queue handling
- Database-specific coupling because transaction log formats differ across engines requiring vendor-specific connectors
- Schema evolution risk where source column renames or type changes can break downstream consumers without registry enforcement

## Instead of it
- [Event Sourcing](event-sourcing.md): Store all changes to application state as an immutable, append-only sequence of domain events, enabling full state reconstruction, temporal queries, and a complete audit trail.
- [Shared Database](shared-database.md): Let several applications or services use the same database, so that they see the same data at once and can change it in one transaction.
- [ETL (Extract-Transform-Load)](etl.md): Move data from heterogeneous sources into a unified destination by extracting raw data, transforming it in an intermediate layer, and loading curated results into an analytical store.
- [Write-Through Cache](write-through-cache.md): Synchronously write every data mutation to both the cache and the backing store so the cache always holds the latest committed state, trading write latency for guaranteed read consistency.
- [Dual Write](dual-write.md): Keep an old and a new copy of the same data current during a migration by writing every change to both, while exactly one of them is authoritative.
- [Polling Publisher](polling-publisher.md): Move messages from an outbox table to a broker with a loop that reads unsent rows, sends them, and removes each row only after the broker has confirmed it.

## Often used together in the pages
[Reconciliation](reconciliation.md), [Outbox Pattern](outbox.md), [Idempotent Operations](idempotent-operations.md), [Read Replica](read-replica.md), [Search Index](search-index.md), [Checkpointing](checkpointing.md)
