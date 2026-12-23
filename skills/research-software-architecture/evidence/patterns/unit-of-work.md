# Unit of Work

Track all objects modified during a business transaction, coordinate persisting those changes as a single atomic operation, and detect concurrency conflicts from simultaneous writes.

Also called: Unit of Work Pattern, Transaction Coordinator, Change Tracker

## Seen in these pages
- [Show who changed what, and undo it](../show-who-changed-what-and-undo-it.md): Saves the change and its entry in one transaction, so that neither exists alone.
- [Test code that needs a database or an outside service](../test-code-that-needs-a-database-or-service.md): Gives one place that commits. Inner code that commits by itself breaks tests that rely on rollback.

## Problem
When domain logic modifies multiple aggregates within a single business transaction, each modification can trigger an immediate database call — fragmenting transactional boundaries, creating excessive round-trips, and making rollback of partial failures nearly impossible.

## How it works
Introduce a mediating object that records all inserts, updates, and deletes performed against domain objects during a business transaction. The Unit of Work maintains an identity map or change tracker that monitors entity state — new, dirty, removed, or clean. When the caller signals completion, it opens a single database transaction, persists all accumulated changes in the correct dependency order, and either commits everything atomically or rolls back on any failure.

## Fits when
- Business transactions that modify multiple aggregates and require all-or-nothing atomicity
- Applications where reducing database round-trips improves throughput on write paths
- Systems using Repository pattern that need a shared transactional scope across repositories
- Domain models with complex object graphs requiring automatic dirty-state detection

## Leave it out when
- Simple single-entity CRUD where each operation is its own natural transaction
- Read-only query paths where no writes occur and no transaction coordination is needed
- Distributed systems spanning multiple databases where Saga pattern is more appropriate
- Event-sourced architectures where append-only event streams replace tracked state mutations

## Costs
- Adds memory overhead from tracking entity state for all loaded objects in the identity map
- Risk of long-lived units holding database connections or locks longer than necessary
- Identity map can grow unbounded in batch-processing scenarios causing memory pressure
- Increases coupling between the Unit of Work and the ORM or persistence framework

## Needs
- [Repository](repository.md): Mediate between the domain and data mapping layers using a collection-like interface for accessing and persisting aggregate roots, decoupling domain logic from persistence infrastructure.

## Does not go with
- [Database per Service](database-per-service.md): Assign each microservice its own private data store, ensuring loose coupling, independent deployability, and technology autonomy at the persistence layer.
- [Event Sourcing](event-sourcing.md): Store all changes to application state as an immutable, append-only sequence of domain events, enabling full state reconstruction, temporal queries, and a complete audit trail.
- [Cache-Aside](cache-aside.md): Reduce data store load and read latency by having the application check a cache before querying the persistent store, populating the cache on misses and invalidating it on writes.
- [Microservices](microservices.md): Structure an application as a collection of small, autonomous services organized around business capabilities, each independently deployable, scalable, and owned by a cross-functional team.

## Often used together in the pages
[Event Sourcing](event-sourcing.md), [Correlation ID Propagation](correlation-id-propagation.md), [Audit Log](audit-log.md), [Change Data Capture (CDC)](change-data-capture.md), [Optimistic Concurrency Control](optimistic-concurrency-control.md), [Outbox Pattern](outbox.md)
