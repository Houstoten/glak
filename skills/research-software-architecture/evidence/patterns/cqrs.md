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

## Instead of it
- [Read Replica](read-replica.md): Take a copy of the same tables when reads are only too many, not of a different shape.
- [Materialized View](materialized-view.md): Take one prepared table or view when only a few heavy reads need another shape.

## Needs
- [Repository](repository.md): Mediate between the domain and data mapping layers using a collection-like interface for accessing and persisting aggregate roots, decoupling domain logic from persistence infrastructure.

## Does not go with
- [Active Record](active-record.md): Wrap a database table row in a domain object that combines data access and business logic, mapping each class to a table and each instance to a row.
