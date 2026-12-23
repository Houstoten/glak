# Sharding

Distribute data across multiple storage nodes via horizontal partitioning keyed on a stable attribute, enabling near-linear scalability beyond single-node capacity and throughput limits.

Also called: Horizontal Sharding, Data Partitioning, Database Sharding

## Seen in these pages
- [Take in a stream of events and count each one once, even after crashes and resends](../ingest-events-without-double-counting.md): Sends events with the same id to the same partition, so that one worker can detect repeats without a shared lookup. Not needed if storage enforces unique ids.
- [Split data across servers and move it safely](../shard-and-rebalance.md): Decides which part a key belongs to, and keeps one trusted map from part to server.

## Problem
A data store hosted on a single server faces hard ceilings in storage capacity, compute throughput, network bandwidth, and geographic proximity to users. Vertical scaling provides only temporary relief at escalating cost.

## How it works
Divide the data store into horizontal partitions called shards, each holding a distinct subset of records with an identical schema. Select a shard key — a stable, high-cardinality attribute of the data — that determines which shard owns each record. Implement shard routing logic using one of three strategies: a lookup map that associates key values with shard locations, range boundaries that group sequential key values into the same shard, or a hash function that distributes keys uniformly across shards.

## Fits when
- Dataset growth will exceed single-node storage capacity within planning horizon
- Write throughput exceeds what vertical scaling can sustain on a single node
- Read latency must be reduced by partitioning hot data across multiple nodes
- Geographic data residency or sovereignty regulations apply

## Leave it out when
- Dataset fits comfortably on a single node with room for projected growth
- Queries frequently join data across partition key boundaries
- Shard key candidates are volatile and would require constant resharding
- Team lacks operational maturity for distributed database management

## Costs
- Cross-shard queries require fan-out aggregation adding latency and code complexity
- Shard rebalancing involves costly data migration with risk of downtime
- Referential integrity and joins across shard boundaries are impractical
- Poor shard key selection causes permanent hotspots or excessive resharding

## Instead of it
- [Database per Service](database-per-service.md): Assign each microservice its own private data store, ensuring loose coupling, independent deployability, and technology autonomy at the persistence layer.

## Often used together in the pages
[Reconciliation](reconciliation.md), [Backpressure](backpressure.md), [Checkpointing](checkpointing.md), [Optimistic Concurrency Control](optimistic-concurrency-control.md), [Orphan Cleanup](orphan-cleanup.md), [At-Least-Once Delivery](at-least-once-delivery.md)
