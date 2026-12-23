# Clean Architecture

Organize code into concentric layers with strictly inward-pointing dependencies, placing business logic at the center and pushing frameworks, databases, and delivery mechanisms to the periphery.

Also called: Uncle Bob's Clean Architecture, Concentric Architecture, The Dependency Rule Architecture

## In a real project: immich-app/immich
Immich, a photo server that people host themselves, written in TypeScript.

- What it does: The inner part first owned an interface for each repository, and the database classes implemented it. In January and February 2025 the team removed these interfaces. Services now name the concrete classes, and queries still stay in the repositories.
- Limits: This shows where the full pattern can be more than needed: the interfaces we looked at had one implementation. The project does not use the name "clean architecture"; that is our reading.
- Before: the service depends on an interface, and the framework supplies the class. https://github.com/immich-app/immich/blob/318dd3236390/server/src/services/base.service.ts#L56
- Now: the service names the concrete class. https://github.com/immich-app/immich/blob/ca99c08a4eca/server/src/services/base.service.ts#L156-L160
- 2024-03-21 (commit): "rename domain `repositories` -> `interfaces`" The interfaces came from the part of the code called "domain", as the pattern asks. https://github.com/immich-app/immich/commit/b588a87d4aad
- 2025-01-21 (pull request, merged): "Migrate `IAccessRepository` to new pattern." One of several small steps that removed the interfaces. The text gives no reason. Do not read it as proof that the pattern failed. https://github.com/immich-app/immich/pull/15490

## Problem
Software systems frequently suffer from tight coupling between business logic and infrastructure concerns such as databases, web frameworks, and third-party libraries.

## How it works
Establish the Dependency Rule: source code dependencies can only point inward toward higher-level policies. Organize code into four concentric rings. Entities (innermost) encapsulate enterprise-wide business rules as objects or data structures representing the most general, highest-level rules that are least likely to change. Use Cases orchestrate entity interactions to fulfill application-specific business requirements; changes here stem from business requirement changes, not technology changes.

## Fits when
- Complex business domains where domain logic changes independently of infrastructure
- Long-lived enterprise systems (5+ year lifespan) where technology stack migrations are anticipated
- Systems requiring high testability with business rules verified without infrastructure dependencies
- Multi-delivery-mechanism applications sharing business logic across web, mobile API, CLI, and batch jobs

## Leave it out when
- Simple CRUD applications with minimal business logic where layer overhead exceeds benefit
- Prototypes, MVPs, or throwaway code where speed-to-market is the primary concern
- Microservices with a single narrow responsibility where a simpler approach suffices
- Stable technology stacks with no anticipated migrations where flexibility benefit is unrealized

## Costs
- Significant upfront investment in defining interfaces, DTOs, and adapter layers before any feature is complete
- Each use case may require an interface, request DTO, response DTO, presenter, and interactor, multiplying file count
- CRUD-heavy applications with minimal business logic gain little from the full layer stack, risking over-engineering
- Multiple abstraction layers introduce indirection that can affect latency-sensitive paths

## Instead of it
- [Hexagonal Architecture](hexagonal-architecture.md): Take it when you mainly want to separate outside systems and do not need fixed rings inside the core.
- [Layered Architecture](layered-architecture.md): Take plain layers when there is one database and no second implementation is planned.

## Needs
- [Dependency Injection](dependency-injection.md): Something outside the core must supply the classes behind the interfaces.

## Does not go with
- [Active Record](active-record.md): Wrap a database table row in a domain object that combines data access and business logic, mapping each class to a table and each instance to a row.
