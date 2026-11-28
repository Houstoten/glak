# Change Data Capture (CDC)

Capture row-level database mutations from the transaction log and propagate them as an ordered event stream to downstream consumers in near real-time, eliminating dual-write hazards and batch ETL latency.

Also called: CDC, Log-Based Replication, Transaction Log Tailing, Incremental Data Capture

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
