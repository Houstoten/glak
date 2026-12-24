# Streaming Pipeline

Continuously ingest, transform, and deliver data from distributed sources to downstream consumers in near-real-time through a multi-stage, partitioned processing topology.

Also called: Real-Time Data Pipeline, Stream Processing Pipeline, Data Streaming Architecture

## Seen in these pages
- [Choose how application data reaches a warehouse for reports](../move-app-data-to-a-warehouse.md): Moves events continuously, with a buffer for times when the warehouse is down.
- [Talk with a voice assistant in real time](../talk-with-a-voice-assistant-in-real-time.md): Passes small pieces between listening, thinking and speaking, so that no stage waits for the whole result of the one before.

## Problem
Organizations generate continuous flows of data from IoT sensors, application logs, user clickstreams, financial transactions, and operational databases. Traditional batch ETL processes introduce latency measured in hours, rendering data stale by the time it reaches consumers.

## How it works
Decompose the data flow into a multi-stage pipeline with clearly separated concerns. A source layer captures raw events from producers and writes them into a durable, partitioned event log. An ingestion layer normalizes heterogeneous formats and routes events to appropriate processing topics. A processing layer applies transformations, enrichments, windowed aggregations, and stream joins on the continuous event flow. A sink layer delivers processed results to databases, data lakes, analytics dashboards, search indices, or downstream services.

## Fits when
- Data freshness is a business requirement with sub-minute latency from event generation to insight delivery
- High-velocity data from IoT sensors, clickstreams, financial markets, or application logs must be processed continuously
- Multiple downstream consumers need the same data stream via fan-out without duplicating ingestion
- Real-time analytics, anomaly detection, or fraud prevention requires immediate reaction to events

## Leave it out when
- Data arrives in periodic bulk dumps where batch ETL suffices and freshness requirements exceed one hour
- Total data volume is small enough that a cron-triggered script handles processing adequately
- The organization lacks distributed systems expertise and the complexity budget for streaming infrastructure
- All consumers tolerate stale data and there are no real-time decision-making requirements

## Costs
- Streaming infrastructure including brokers, processors, state stores, and schema registries adds significant operational complexity
- Always-on compute resources for real-time processing are more expensive than periodic batch jobs for equivalent data volumes
- Exactly-once delivery across distributed stages requires careful idempotency design and transactional patterns
- Event-time skew, out-of-order arrivals, and late data require watermarking strategies that increase conceptual complexity

## Instead of it
- [ETL (Extract-Transform-Load)](etl.md): Move data from heterogeneous sources into a unified destination by extracting raw data, transforming it in an intermediate layer, and loading curated results into an analytical store.

## Needs
- [Publish-Subscribe](publish-subscribe.md): Decouple event producers from consumers by routing messages through a broker that fans out each published message to all interested subscribers asynchronously.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Change Data Capture (CDC)](change-data-capture.md), [Checkpointing](checkpointing.md), [Data Warehouse](data-warehouse.md), [Denormalization](denormalization.md), [ELT (Extract, Load, Transform)](elt.md)
