# Modular Monolith

Organize a single-deployment-unit application into loosely coupled, domain-oriented modules with enforced boundaries and stable facade APIs.

Also called: Modular Component Architecture, Domain-Oriented Monolith, Structured Monolith

## Seen in these pages
- [Decide which part of the code may use which other part](../limit-what-parts-may-import.md): Keeps parts of one program separate, each with its own public interface.
- [Share one database, or let each part own its data](../share-a-database-or-own-the-data.md): Keeps one application and one database, with clear parts inside. It gives most of the order without the costs of separate databases.
- [Split a service into several, or keep one with clear parts](../split-or-keep-one-service.md): The choice to keep one service and give it clear parts.
- [Structure a mobile app: modules, state, offline data and shared code](../structure-a-mobile-app.md): Divides one app into feature modules with a public and a private part.

## Problem
As monolithic applications grow, code for each business capability scatters across technical layers, making changes slow and risky. Developers take shortcuts under deadline pressure, allowing coupling to seep across domain boundaries that lack physical enforcement.

## How it works
Structure the codebase around DDD subdomains or bounded contexts rather than technical layers. Each module contains all its technical layers vertically and encapsulates implementation details behind a coarse-grained facade API that accepts and returns DTOs rather than domain entities. Modules communicate through well-defined interfaces, either synchronous method calls for simple cases or an in-process event bus for loosely coupled collaboration. Each module ideally owns its own database schema within a shared database, and no module accesses another modules tables directly.

## Fits when
- Monolith has outgrown a single teams cognitive capacity and changes are becoming slow and risky
- Business domain has identifiable bounded contexts that can serve as module boundaries
- Two or more teams need to work on the same application with minimal cross-team coordination
- Greenfield project where the domain is not yet fully understood and boundaries need discovery before physical separation

## Leave it out when
- Simple CRUD application with minimal domain logic where modular boundaries add unnecessary ceremony
- Specific components have dramatically different throughput requirements demanding independent scaling
- Different domains genuinely require different languages or runtimes for optimal implementation
- Regulatory compliance mandates physical process and data isolation between domains

## Costs
- All modules scale together as one unit, so a module handling disproportionate load cannot scale independently
- All modules must use the same language, runtime, and framework with no polyglot flexibility
- A memory leak or crash in one module takes down the entire application with no blast-radius isolation
- Without physical enforcement developers can bypass module boundaries through reflection, shared utilities, or direct database queries

## Instead of it
- [Layered Architecture](layered-architecture.md): Organize application components into horizontal layers with strict downward dependencies, isolating presentation, business logic, and data access concerns.
- [Microservices](microservices.md): Structure an application as a collection of small, autonomous services organized around business capabilities, each independently deployable, scalable, and owned by a cross-functional team.
- [Model-View-Controller](model-view-controller.md): Separate an application into Model, View, and Controller components so that data, presentation, and input handling can evolve and be tested independently.
- [Serverless](serverless.md): Delegate infrastructure management to cloud providers, running business logic in ephemeral event-triggered functions and managed services to eliminate server provisioning.
- [Plugin Architecture](plugin-architecture.md): Keep a small core that defines extension points, and let separately built and released plugins add features through them without changes to the core.
- [Database per Service](database-per-service.md): Assign each microservice its own private data store, ensuring loose coupling, independent deployability, and technology autonomy at the persistence layer.

## Does not go with
- [Database per Service](database-per-service.md): Assign each microservice its own private data store, ensuring loose coupling, independent deployability, and technology autonomy at the persistence layer.
- [Sidecar](sidecar.md): Deploy auxiliary components as co-located but process-isolated containers alongside the primary application to encapsulate cross-cutting concerns with language independence and shared lifecycle.
- [Active Record](active-record.md): Wrap a database table row in a domain object that combines data access and business logic, mapping each class to a table and each instance to a row.

## Often used together in the pages
[Architecture Fitness Function](architecture-fitness-function.md), [Bounded Context](bounded-context.md), [Database per Service](database-per-service.md), [Layered Architecture](layered-architecture.md), [Facade](facade.md), [Architecture Decision Records](architecture-decision-records.md)
