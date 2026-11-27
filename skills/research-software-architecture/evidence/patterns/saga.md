# Saga

Coordinate distributed transactions across multiple services using a sequence of local transactions with compensating actions to maintain data consistency without two-phase commit.

Also called: Saga Pattern, Distributed Saga, Long-Running Transaction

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
