# Database per Service

Assign each microservice its own private data store, ensuring loose coupling, independent deployability, and technology autonomy at the persistence layer.

Also called: Private Database per Service, Decentralized Data Management, Service-Scoped Persistence

## Seen in these pages
- [Share one database, or let each part own its data](../share-a-database-or-own-the-data.md): Describes the full separation, in which only the owner can reach its data.
- [Split a service into several, or keep one with clear parts](../split-or-keep-one-service.md): After a split, only one service writes a table. Without this the parts still cannot change or be released alone.

## In a real project: mozilla/fxa
Mozilla accounts, the login system for Firefox. One repository holds several services.

- What it does: The profile service has its own MySQL database. It does not share tables with the login service, and learns about deleted accounts through messages.
- Limits: The rule is not strict. The admin server is configured with direct access to three of the databases, so a change of tables must consider it as well.
- A message about a deleted account makes the profile service remove its own data. https://github.com/mozilla/fxa/blob/714006d6bdae/packages/fxa-profile-server/lib/events.js#L86-L90
- Three separate databases, and one tool that is set up to reach all of them. https://github.com/mozilla/fxa/blob/714006d6bdae/packages/fxa-admin-server/src/config/index.ts#L78-L82

## Problem
In a microservices architecture, services must be independently developable, deployable, and scalable. When multiple services share a single database, schema coupling emerges — changes to one service's tables can break others, requiring cross-team coordination for every migration.

## How it works
Assign each microservice its own private data store and enforce isolation through access controls so only the owning service has credentials to read and write its data. Other services access the data exclusively through the owning service's API (REST, gRPC, or domain events).

## Fits when
- Microservices architecture with independently deployable services owned by separate teams
- Services have fundamentally different data access patterns (graph, document, relational, key-value)
- Different compliance or security requirements per service demand isolated data stores
- High availability requirements where blast radius of a single database failure must be minimized

## Leave it out when
- Small team running a single-application monolith where coordination overhead outweighs benefits
- Business transactions heavily require multi-table ACID joins across what would be service boundaries
- Early migration stages where service boundaries are not yet clearly defined
- Operational maturity is insufficient to manage heterogeneous database infrastructure

## Costs
- No straightforward ACID transactions across service boundaries — requires Saga for distributed consistency
- Cross-service joins require API Composition or CQRS materialized views instead of SQL joins
- Must embrace eventual consistency rather than strong consistency across services
- Managing multiple database technologies increases operational complexity (backup, monitoring, patching)

## Instead of it
- [Modular Monolith](modular-monolith.md): Take one application with separate tables for each part when one team releases everything together. You keep joins and transactions.
- [Sharding](sharding.md): Distribute data across multiple storage nodes via horizontal partitioning keyed on a stable attribute, enabling near-linear scalability beyond single-node capacity and throughput limits.
- [Shared Database](shared-database.md): Let several applications or services use the same database, so that they see the same data at once and can change it in one transaction.

## Needs
- [Bounded Context](bounded-context.md): Define explicit boundaries around cohesive subdomains so each context owns its ubiquitous language, domain model, and data schema, enabling autonomous evolution and clear integration contracts.

## Does not go with
- [Unit of Work](unit-of-work.md): Track all objects modified during a business transaction, coordinate persisting those changes as a single atomic operation, and detect concurrency conflicts from simultaneous writes.
- [Layered Architecture](layered-architecture.md): Organize application components into horizontal layers with strict downward dependencies, isolating presentation, business logic, and data access concerns.
- [Active Record](active-record.md): Wrap a database table row in a domain object that combines data access and business logic, mapping each class to a table and each instance to a row.
- [Modular Monolith](modular-monolith.md): Organize a single-deployment-unit application into loosely coupled, domain-oriented modules with enforced boundaries and stable facade APIs.

## Often used together in the pages
[Bounded Context](bounded-context.md), [Modular Monolith](modular-monolith.md), [Architecture Fitness Function](architecture-fitness-function.md), [Saga](saga.md), [Shared Database](shared-database.md), [Circuit Breaker](circuit-breaker.md)
