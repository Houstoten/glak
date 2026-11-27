# CQRS

Separate read and write operations into distinct models, allowing each to be optimized, scaled, and evolved independently.

Also called: Command Query Responsibility Segregation, Command-Query Separation at Architecture Level

## Problem
Systems with significantly different read and write workloads suffer when forced into a single data model. Read-heavy workloads need denormalized, fast-access views while write workloads need normalized, consistent command processing.

## How it works
Split the application into a command side (handling creates, updates, deletes with validation and domain logic) and a query side (handling reads via optimized DTOs and projections). Commands represent business-level tasks, not low-level data mutations. Queries never alter state. The two sides may share a single database with separate models (foundational CQRS) or use distinct data stores synchronized via domain events (advanced CQRS). With separate stores, the write model publishes events that the read model subscribes to for building denormalized, query-optimized views.

## Fits when
- Read/write ratio exceeds 10:1
- Read and write models have fundamentally different shapes
- Independent scaling of reads and writes is needed
- Complex domain logic benefits from a dedicated write model

## Leave it out when
- Simple CRUD applications with balanced read/write load
- Strong consistency is non-negotiable across all operations
- Team is small or unfamiliar with eventual consistency patterns
- Domain model is simple with no complex business rules

## Costs
- Increased system complexity and operational overhead
- Eventual consistency between command and query models when using separate stores
- Requires event or synchronization infrastructure for separate data stores
- Harder to debug since traces span two distinct models
