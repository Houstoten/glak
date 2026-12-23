# Domain Event

Capture meaningful state changes within domain aggregates as immutable event objects, enabling decoupled side-effect handling and cross-boundary communication.

Also called: Domain Notification, Aggregate Event, DDD Event

## Seen in these pages
- [Let parts of one application call each other directly, or through events](../direct-calls-or-events.md): Describes something that already happened, so other parts can react without the sender knowing them.
- [Break a circular dependency between modules or services](../break-a-circular-dependency.md): The lower part announces that something happened and needs no answer. Not suitable when the caller needs a result or must stop on an error.

## Problem
When multiple aggregates or services must react to a single state change, embedding side-effect logic directly in the triggering code creates tight coupling and violates the Single Responsibility Principle. Adding a new reaction means modifying the originating aggregate, breaking the Open/Closed Principle.

## How it works
Organize domain logic around aggregates that emit immutable domain event objects whenever they undergo meaningful state transitions. Events are named in past tense using the ubiquitous language (e.g., OrderPlaced, PaymentProcessed) and carry all context that handlers need. Rather than dispatching immediately, events are collected on the aggregate's base entity during the business operation. A mediator or dispatcher publishes them at a controlled point, typically during the unit-of-work commit, separating what happened from what should react.

## Fits when
- Multiple aggregates must react to a single state change within the same bounded context
- Business rules require side effects that should be decoupled from the triggering operation
- Systems need an audit trail of domain-significant state changes
- Choreography-based saga coordination is needed across microservices

## Leave it out when
- Simple CRUD applications where state changes have no meaningful side effects
- Single-aggregate operations with no cross-aggregate coordination needs
- Teams lacking DDD experience where the added complexity outweighs decoupling benefits
- Performance-critical hot paths where in-memory dispatch overhead is unacceptable

## Costs
- Requires event classes, dispatcher infrastructure, handler registration, and dispatch timing decisions, adding significant ceremony for simple use cases
- Event-driven logic is harder to trace than direct method calls; developers must understand the dispatch mechanism to follow execution paths
- The choice between pre-commit and post-commit dispatch has profound implications for consistency, error handling, and compensatory actions
- Post-commit dispatch and integration events introduce eventual consistency, requiring compensatory actions and tolerance for temporary stale data

## Instead of it
- [Command](command.md): Encapsulate a request as a standalone object binding receiver, action, and arguments, enabling parameterized invocation, queued execution, undo/redo, and uniform cross-cutting decoration.
- [Observer](observer.md): Define a one-to-many dependency so that when a subject changes state, all registered observers are automatically notified and updated, enabling loose coupling and dynamic subscription.

## Special form of
- [Observer](observer.md): Define a one-to-many dependency so that when a subject changes state, all registered observers are automatically notified and updated, enabling loose coupling and dynamic subscription.

## Often used together in the pages
[Dependency Injection](dependency-injection.md), [Observer](observer.md), [Outbox Pattern](outbox.md), [Event-Driven Architecture](event-driven-architecture.md), [Mediator](mediator.md), [Service Layer](service-layer.md)
