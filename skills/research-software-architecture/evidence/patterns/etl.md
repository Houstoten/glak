# ETL (Extract-Transform-Load)

Move data from heterogeneous sources into a unified destination by extracting raw data, transforming it in an intermediate layer, and loading curated results into an analytical store.

Also called: Extract-Transform-Load, ETL Pipeline, Data Integration Pipeline, Batch Data Pipeline

## Seen in these pages
- [Choose how application data reaches a warehouse for reports](../move-app-data-to-a-warehouse.md): Copies data in repeatable steps, with a fixed time range for each run.
- [Build pipeline steps that can run again and fill in past days](../build-pipeline-steps-that-can-run-again.md): Splits the work into steps that read stored input and write stored output, so one step can be repeated without the others.
- [Handle bad records and source data that changes](../handle-bad-records-and-changed-source-data.md): Keeps the raw input as it arrived, apart from the cleaned tables, so every repair can start again from the original.
- [Import a large file from a user in the background and report the bad rows](../import-a-large-file-from-a-user.md): Separates reading, checking and loading. Rows are first copied to a staging table or to chunk files, and real data changes only after the file format was checked.

## Problem
Organizations accumulate data across dozens of operational systems — transactional databases, SaaS platforms, APIs, flat files, message queues — each with its own schema, encoding, and quality characteristics.

## How it works
Decompose data integration into three discrete, pipelineable phases. Extract reads data from source systems using full extraction, incremental extraction via timestamps or sequence IDs, or Change Data Capture from transaction logs, with production protection via read replicas, off-peak scheduling, and rate limiting.

## Fits when
- Data warehousing and business intelligence where data must be cleaned and structured before analysis
- Regulatory and compliance environments requiring staged audits and data lineage before loading
- Complex transformation logic involving business rules cross-source joins deduplication and quality enforcement
- Source systems with constrained compute where transformation must be offloaded from OLTP databases

## Leave it out when
- Real-time or near-real-time data requirements where stream processing or event-driven architectures are needed
- Target system has sufficient compute for in-warehouse transformation making ELT more appropriate
- Simple data replication without transformation where CDC or database mirroring suffices
- Raw data preservation is critical for exploratory analysis or ML feature engineering

## Costs
- Introduces batch latency making data stale by hours or days when it reaches the warehouse
- Transformation engine becomes a central bottleneck that scales independently of source and target
- Tight coupling to source schemas makes pipelines brittle as schema evolution cascades into ETL failures
- Growing complexity as more sources are added creating an entangled web of interdependent pipelines

## Instead of it
- [Event-Driven Architecture](event-driven-architecture.md): Decouple system components by routing all inter-service communication through asynchronous events, enabling independent scaling, fault isolation, and real-time responsiveness.
- [Streaming Pipeline](streaming-pipeline.md): Continuously ingest, transform, and deliver data from distributed sources to downstream consumers in near-real-time through a multi-stage, partitioned processing topology.
- [Change Data Capture (CDC)](change-data-capture.md): Capture row-level database mutations from the transaction log and propagate them as an ordered event stream to downstream consumers in near real-time, eliminating dual-write hazards and batch ETL latency.
- [ELT (Extract, Load, Transform)](elt.md): Load source data into the warehouse almost unchanged and transform it there with SQL, so that a changed rule can be applied to all history without asking the source again.
- [Materialized View](materialized-view.md): Pre-compute and persist query results as read-optimized data structures so that complex joins, aggregations, or cross-service queries resolve instantly without re-executing at read time.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Checkpointing](checkpointing.md), [Reconciliation](reconciliation.md), [ELT (Extract, Load, Transform)](elt.md), [Upsert](upsert.md), [Dead Letter Queue](dead-letter-queue.md)
