# ETL (Extract-Transform-Load)

Move data from heterogeneous sources into a unified destination by extracting raw data, transforming it in an intermediate layer, and loading curated results into an analytical store.

Also called: Extract-Transform-Load, ETL Pipeline, Data Integration Pipeline, Batch Data Pipeline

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
