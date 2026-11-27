# Event Sourcing

Store all changes to application state as an immutable, append-only sequence of domain events, enabling full state reconstruction, temporal queries, and a complete audit trail.

Also called: Event Store Pattern, Event Log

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
