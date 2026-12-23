# Service Layer

Define an application boundary with a service layer that coordinates use-case responses, manages transactions, and delegates domain logic to domain objects.

Also called: Application Facade, Application Service Layer

## Seen in these pages
- [Put nothing, a proxy, an API gateway or a backend per frontend between clients and services](../choose-an-api-gateway-or-a-backend-per-frontend.md): Keeps business rules and object permissions in the services, so that nothing depends on the way a request came in.
- [Choose an API style: REST, GraphQL, gRPC or messages](../choose-an-api-style.md): Holds the business rules and permission checks once, below every API style.
- [Let parts of one application call each other directly, or through events](../direct-calls-or-events.md): Gives a part one clear interface that other parts call directly.
- [Put business logic in controllers, services, models or the database](../where-business-logic-lives.md): Gives each action one entry point that checks permission, sets the transaction and starts later effects.

## Problem
Enterprise applications expose their functionality through multiple client types including web interfaces, REST APIs, batch processors, and integration gateways. Each client independently implements transaction management, authorization checks, notification dispatch, and workflow orchestration around the same domain operations.

## How it works
Introduce a dedicated layer of service classes positioned between presentation and domain layers. Each service method represents a complete application use case with a coarse-grained signature. The service coordinates domain objects to fulfill the use case, manages transaction boundaries, dispatches notifications, enforces authorization, and handles cross-cutting concerns such as audit logging. Domain logic stays within domain objects where it belongs. The service layer acts purely as an orchestrator, keeping itself as thin as possible to avoid creating an anemic domain model.

## Fits when
- Multiple client types need access to the same business operations such as web UI, REST API, CLI, and batch jobs
- Use case responses require coordinating multiple transactional resources like database writes plus message queue publishes plus email dispatch
- Application logic including notifications, integration calls, and workflow steps must be separated from domain logic
- Controllers have become bloated with business orchestration that should be shared across entry points

## Leave it out when
- Single client type with simple CRUD operations where the presentation layer can interact directly with repositories
- Application complexity is low and does not justify the additional abstraction layer
- Logic naturally fits within domain objects or controllers without cross-cutting coordination needs
- Transaction Script is sufficient because the domain is not complex enough for a Domain Model

## Costs
- Adds an architectural layer that may be unnecessary for simple single-client CRUD applications
- Risk of anemic domain model when developers migrate business logic into services, leaving domain objects as data-only containers
- Cascading change overhead where adding an operation requires modifications across service interface, implementation, and DTOs
- Coarse-grained API tempts premature distribution, adding Data Transfer Object complexity before it is needed

## Instead of it
- [Active Record](active-record.md): Wrap a database table row in a domain object that combines data access and business logic, mapping each class to a table and each instance to a row.
- [Event-Driven Architecture](event-driven-architecture.md): Decouple system components by routing all inter-service communication through asynchronous events, enabling independent scaling, fault isolation, and real-time responsiveness.

## Special form of
- [Layered Architecture](layered-architecture.md): Organize application components into horizontal layers with strict downward dependencies, isolating presentation, business logic, and data access concerns.
- [Facade](facade.md): Provide a unified, simplified interface to a complex subsystem, shielding clients from internal dependencies and reducing coupling between consumers and the subsystem's many classes.

## Often used together in the pages
[Load Balancing](load-balancing.md), [Backend for Frontend](backend-for-frontend.md), [GraphQL](graphql.md), [Outbox Pattern](outbox.md), [Correlation ID Propagation](correlation-id-propagation.md), [Graceful Degradation](graceful-degradation.md)
