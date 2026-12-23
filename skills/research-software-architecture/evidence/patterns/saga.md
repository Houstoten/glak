# Saga

Coordinate distributed transactions across multiple services using a sequence of local transactions with compensating actions to maintain data consistency without two-phase commit.

Also called: Saga Pattern, Distributed Saga, Long-Running Transaction

## Seen in these pages
- [Share one database, or let each part own its data](../share-a-database-or-own-the-data.md): Replaces a transaction over two databases with steps that can be undone.
- [Run a long workflow that survives crashes](../long-running-workflow-that-survives-crashes.md): Defines steps that undo earlier ones when a later step fails for good.
- [Take a payment or order and reliably tell other services](../pay-and-notify.md): Refunds or voids the payment when a later step, such as reserving stock, cannot finish.

## Problem
In microservices architectures, each service owns its own database. Traditional distributed transactions using two-phase commit are impractical across independently managed data stores due to tight coupling, performance bottlenecks, and single points of failure.

## How it works
Implement each cross-service business transaction as a saga: a sequence of local transactions where each step atomically updates its service's database and publishes an event or message triggering the next step. If any step fails due to a business rule violation, the saga executes compensating transactions in reverse order to undo changes made by preceding steps. Two coordination approaches exist: choreography, where services react to each other's domain events with no central controller, and orchestration, where a centralized saga orchestrator directs participants and manages failure recovery.

## Fits when
- Business transactions that span three or more microservices
- Need data consistency in distributed systems without tight coupling
- Need to roll back or compensate when one step in a multi-service flow fails
- Long-running business processes such as order fulfillment or insurance claims

## Leave it out when
- Simple transactions within a single service or database where ACID suffices
- Strong consistency is required with no tolerance for intermediate visible states
- Few tightly-coupled services where two-phase commit remains feasible
- Operations that are inherently irreversible and cannot have compensating actions

## Costs
- Compensating transactions must be explicitly designed for each step with no automatic rollback
- Lacks ACID isolation so concurrent sagas risk data anomalies like lost updates and dirty reads
- Debugging and tracing across multiple services in a saga is complex
- Choreography becomes confusing as the number of participants grows

## Instead of it
- [Reconciliation Loop](reconciliation-loop.md): Keep a system in its declared state by repeatedly comparing what is wanted with what exists and taking the next small step to close the difference.
- [Two-Phase Commit](two-phase-commit.md): Make one transaction commit in several databases or shards, or in none, by asking each to promise first and then recording one durable decision.

## Needs
- [Repository](repository.md): Mediate between the domain and data mapping layers using a collection-like interface for accessing and persisting aggregate roots, decoupling domain logic from persistence infrastructure.

## Often used together in the pages
[Outbox Pattern](outbox.md), [Retry](retry.md), [Timeout](timeout.md), [Idempotent Operations](idempotent-operations.md), [Bounded Context](bounded-context.md), [Database per Service](database-per-service.md)
