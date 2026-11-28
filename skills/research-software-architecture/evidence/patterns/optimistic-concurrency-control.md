# Optimistic Concurrency Control

Detect conflicting concurrent modifications at commit time by comparing version markers rather than holding locks, enabling lock-free read access and retrying only when stale writes are discovered.

Also called: Optimistic Locking, Optimistic Offline Lock, Version-Based Concurrency, OCC

## Problem
When multiple sessions or processes read and modify the same data concurrently, the default last-writer-wins behavior silently overwrites earlier changes, causing lost updates that go undetected until data corruption surfaces.

## How it works
Attach a version marker to each entity — an integer version number, timestamp, hash, or ETag. When a transaction reads an entity, it captures the current version. Upon committing changes, the system atomically verifies that the stored version still matches the previously read version. If the versions match, the update proceeds and the version increments. If another transaction modified the entity in the interim, the version mismatch raises a concurrency conflict and the committing transaction is rejected. The caller must reload the current state and retry with fresh data.

## Fits when
- Read-heavy workloads with low write contention where most transactions complete without conflict
- Web applications where business transactions span multiple HTTP requests making lock holding impractical
- Distributed systems where acquiring and holding locks across network boundaries is expensive or unreliable
- REST APIs requiring concurrency control via ETag conditional headers

## Leave it out when
- High-contention write scenarios where the same records are frequently modified by many concurrent writers
- Short-lived single-database transactions where row-level locking is cheap and deadlock risk is minimal
- Batch processing operations targeting the same entity set where retry overhead exceeds lock wait cost
- Systems where user experience cannot tolerate late-stage save failures and retry prompts

## Costs
- Wasted work when conflicts occur since all processing since the read must be discarded and repeated
- Degrades under high write contention due to frequent retries increasing latency and resource consumption
- Starvation risk for long-running transactions that repeatedly lose version races to faster concurrent writers
- Requires version columns or timestamps on every concurrency-controlled entity adding storage overhead
