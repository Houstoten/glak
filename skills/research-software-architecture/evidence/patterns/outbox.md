# Outbox Pattern

Guarantee atomic publication of domain events by writing outbound messages to a database outbox table within the same transaction as business data.

Also called: Transactional Outbox, Outbox Table Pattern, Reliable Event Publishing

## Problem
In distributed systems, a service frequently needs to perform two operations atomically: persist a state change to its local database and notify other services of that change via a message broker. This is the dual-write problem.

## How it works
The service writes its business entity mutation and a corresponding event record into the same database transaction. The event is stored in a dedicated outbox table (relational databases) or as an embedded document property (NoSQL databases). A separate message relay component asynchronously reads unprocessed outbox entries and publishes them to the message broker.

## Fits when
- Microservices that must atomically update their database and publish domain events to a message broker
- Event-driven architectures where services communicate through asynchronous events
- Systems implementing Saga orchestration or choreography that rely on reliable event delivery
- CQRS architectures where write-side state changes must propagate to read-side projections

## Leave it out when
- Simple single-service applications with no need to notify external systems of state changes
- Systems where strong immediate consistency across all services is non-negotiable and 2PC is acceptable
- When consumers cannot be made idempotent and duplicate processing carries unacceptable business risk
- Synchronous request-response patterns where the caller needs an immediate confirmed downstream response

## Costs
- Provides at-least-once delivery only, requiring all consumers to implement idempotent processing
- Introduces eventual consistency between source and downstream services
- CDC relay requires managing Kafka Connect infrastructure, connectors, and consumer lag monitoring
- Outbox event payloads become part of the service public API, requiring backward-compatible schema evolution
