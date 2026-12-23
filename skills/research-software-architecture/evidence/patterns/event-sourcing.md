# Event Sourcing

Store all changes to application state as an immutable, append-only sequence of domain events, enabling full state reconstruction, temporal queries, and a complete audit trail.

Also called: Event Store Pattern, Event Log

## Seen in these pages
- [Run a long workflow that survives crashes](../long-running-workflow-that-survives-crashes.md): Stores progress as an ordered list of events, which allows replay and gives a full history.
- [Show who changed what, and undo it](../show-who-changed-what-and-undo-it.md): Makes the list of changes the main data. This is a much larger decision, and a history for users does not need it.

## Problem
Traditional CRUD systems persist only the latest state snapshot, discarding the history of how data evolved.

## How it works
Replace direct state mutation with appending immutable event objects to a chronological, append-only event store. Each event captures a domain-meaningful state change named in past tense (e.g., OrderPlaced, PaymentProcessed). The event store serves as the single source of truth. Current state is reconstructed by replaying events in sequence against an entity (aggregate rehydration). For query performance, build separate materialized views (projections) asynchronously from the event stream. Periodically persist snapshots to avoid replaying the full event history for long-lived entities.

## Fits when
- Audit trail and compliance are first-class business requirements
- Need to capture the intent and reason behind every state change
- Temporal queries or point-in-time state reconstruction are required
- High write contention where append-only operations eliminate locking

## Leave it out when
- Simple CRUD applications with no audit or temporal requirements
- Domains requiring strong real-time consistency across all read operations
- Simple domains with straightforward business logic and low complexity
- Low write contention where traditional CRUD performs adequately

## Costs
- High architectural complexity with a steep learning curve for the entire team
- Eventual consistency between the event store and materialized read views
- Event schema versioning is difficult as old and new formats must coexist
- Event store grows indefinitely, requiring archival and snapshot strategies

## Instead of it
- [Audit Log](audit-log.md): You need a history of who changed what, next to normal tables.
- [Change Data Capture (CDC)](change-data-capture.md): Capture row-level database mutations from the transaction log and propagate them as an ordered event stream to downstream consumers in near real-time, eliminating dual-write hazards and batch ETL latency.
- [Soft Delete](soft-delete.md): Mark database records as logically deleted via a flag or timestamp instead of physically removing them, preserving data for recovery, auditing, and referential integrity.
- [Command](command.md): Encapsulate a request as a standalone object binding receiver, action, and arguments, enabling parameterized invocation, queued execution, undo/redo, and uniform cross-cutting decoration.

## Needs
- [Repository](repository.md): Mediate between the domain and data mapping layers using a collection-like interface for accessing and persisting aggregate roots, decoupling domain logic from persistence infrastructure.

## Does not go with
- [Unit of Work](unit-of-work.md): Track all objects modified during a business transaction, coordinate persisting those changes as a single atomic operation, and detect concurrency conflicts from simultaneous writes.

## Often used together in the pages
[Optimistic Concurrency Control](optimistic-concurrency-control.md), [Outbox Pattern](outbox.md), [Durable Execution](durable-execution.md), [Reconciliation Loop](reconciliation-loop.md), [Saga](saga.md), [Distributed Lock](distributed-lock.md)
