# Database per Service

Assign each microservice its own private data store, ensuring loose coupling, independent deployability, and technology autonomy at the persistence layer.

Also called: Private Database per Service, Decentralized Data Management, Service-Scoped Persistence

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
