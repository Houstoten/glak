# Eventual Consistency

Allow temporary data divergence across distributed replicas in exchange for higher availability, lower latency, and partition tolerance, guaranteeing convergence given sufficient time.

Also called: BASE (Basically Available, Soft-state, Eventually consistent), Optimistic Replication, Lazy Replication

## Seen in these pages
- [Keep a search index in step with the database without losing or reversing changes](../keep-search-in-sync-with-the-database.md): Makes the delay explicit. Right after a save, show the user's own change from the database, not from search.
- [Read from database replicas without hiding a user's own changes](../read-replicas-without-stale-reads.md): State openly that other users may see a change late, and list the reads for which that is not acceptable.

## Problem
In distributed systems where data is replicated across multiple nodes or services, enforcing strong consistency requires synchronous coordination protocols that introduce latency, reduce throughput, and create availability bottlenecks.

## How it works
Accept temporary data divergence across replicas by propagating updates asynchronously rather than synchronously. The system acknowledges writes immediately to the local replica and propagates changes to other replicas in the background. Conflict detection and resolution mechanisms handle concurrent writes during the inconsistency window: last-writer-wins for simplicity, vector clocks for causal ordering, CRDTs for automatic conflict-free merging, or application-level merge logic for domain-specific resolution.

## Fits when
- Systems prioritizing availability over immediate consistency in CAP terms
- Global platforms requiring low-latency access across geographic regions
- High-throughput applications where coordination bottlenecks are unacceptable
- Read-heavy workloads where temporary staleness is tolerable such as social feeds, catalogs, and profiles

## Leave it out when
- Financial transactions requiring atomicity where double-spending is unacceptable
- Inventory management for scarce items where overselling causes material harm
- Audit trails requiring strict operation ordering for compliance
- Healthcare systems where stale patient data could cause harm

## Costs
- Clients may observe stale data during the consistency window causing user confusion after writes
- Concurrent updates to the same data on different replicas create conflicts requiring resolution strategies
- Developers must handle stale reads, design idempotent operations, and build compensating transactions
- Business logic errors from inconsistent reads are difficult to reproduce after the window closes

## Instead of it
- [Two-Phase Commit](two-phase-commit.md): All stores must change together, and all of them support it.
- [Quorum](quorum.md): Accept an operation only when enough replicas confirm it that any two such groups share a member, so the system works through failures without losing or contradicting decisions.

## Needs
- [Reconciliation](reconciliation.md): Lost updates are only found by comparing the copies.

## Often used together in the pages
[Optimistic Concurrency Control](optimistic-concurrency-control.md), [Retry](retry.md), [Change Data Capture (CDC)](change-data-capture.md), [Reconciliation](reconciliation.md), [Search Index](search-index.md), [Dead Letter Queue](dead-letter-queue.md)
