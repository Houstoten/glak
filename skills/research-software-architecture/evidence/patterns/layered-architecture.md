# Layered Architecture

Organize application components into horizontal layers with strict downward dependencies, isolating presentation, business logic, and data access concerns.

Also called: Horizontal Layering

## Seen in these pages
- [Decide which part of the code may use which other part](../limit-what-parts-may-import.md): Gives the parts an order, so that a rule can say which may import which.
- [Choose how to organise the code of a game](../structure-a-game.md): Keeps the rules below drawing, sound and input. Drawing reads the state and never changes it.

## Problem
As applications grow in complexity, entangling user interface logic, business rules, and data access into a single undifferentiated codebase creates cascading change propagation, where modifications in one concern ripple unpredictably into others. Testing requires standing up the entire stack because no single concern can be exercised in isolation.

## How it works
Introduce horizontal separation by grouping related functionality into distinct layers with well-defined interfaces between them. Each layer encapsulates a specific technical concern. The Presentation Layer handles user interaction, HTTP request routing, and response rendering. The Business or Domain Layer implements business rules, validations, calculations, and workflows. The Persistence or Data Access Layer manages data retrieval and storage operations, query construction, and ORM mappings. The Database Layer provides the actual data store.

## Fits when
- Starting a new project when the optimal architecture is not yet known and a safe default is needed
- Small-to-medium business applications and websites with stable, well-understood requirements
- Applications where the team is organized by technical specialty (frontend, backend, DBA)
- Migrating on-premises applications to the cloud with minimal rearchitecting

## Leave it out when
- High-performance, low-latency systems that cannot tolerate layer traversal overhead
- Systems requiring fine-grained independent scaling of individual components
- Applications requiring continuous deployment and independent release cycles for features
- Large, complex domains better served by domain-driven decomposition with bounded contexts

## Costs
- Even small changes may require redeploying the entire monolithic application
- Requests passing through layers with no meaningful processing waste resources (sinkhole anti-pattern)
- Tightly coupled monolithic deployment makes fine-grained independent scaling expensive
- Each request traverses multiple layers adding latency even when intermediate layers perform no processing

## Instead of it
- [Architecture Fitness Function](architecture-fitness-function.md): The rule about parts must be checked by a program at every change.
- [Clean Architecture](clean-architecture.md): Organize code into concentric layers with strictly inward-pointing dependencies, placing business logic at the center and pushing frameworks, databases, and delivery mechanisms to the periphery.
- [Event-Driven Architecture](event-driven-architecture.md): Decouple system components by routing all inter-service communication through asynchronous events, enabling independent scaling, fault isolation, and real-time responsiveness.
- [Feature-First Organization](feature-first-organization.md): Put all code of one feature into one folder or module, instead of one folder for each technical kind such as controllers, models and views.
- [Hexagonal Architecture](hexagonal-architecture.md): Isolate core logic from infrastructure by defining technology-agnostic ports and pluggable adapters, enabling the system to be driven equally by users, tests, APIs, or batch scripts.
- [Microservices](microservices.md): Structure an application as a collection of small, autonomous services organized around business capabilities, each independently deployable, scalable, and owned by a cross-functional team.

## Does not go with
- [Database per Service](database-per-service.md): Assign each microservice its own private data store, ensuring loose coupling, independent deployability, and technology autonomy at the persistence layer.
- [Bounded Context](bounded-context.md): Define explicit boundaries around cohesive subdomains so each context owns its ubiquitous language, domain model, and data schema, enabling autonomous evolution and clear integration contracts.

## Often used together in the pages
[Modular Monolith](modular-monolith.md), [Facade](facade.md), [Architecture Decision Records](architecture-decision-records.md), [Architecture Fitness Function](architecture-fitness-function.md), [Entity Component System](entity-component-system.md), [Plugin Architecture](plugin-architecture.md)
