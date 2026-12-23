# Aggregate Root

Designate a single root entity as the sole entry point for all mutations within a cluster of related domain objects, enforcing transactional consistency and business invariants atomically.

Also called: DDD Aggregate, Aggregate, Consistency Boundary Root

## Seen in these pages
- [Put business logic in controllers, services, models or the database](../where-business-logic-lives.md): The choice "models with behaviour" keeps rules about a small group of records next to their data. An aggregate root is the strict form, with one entry point for the group.

## In a real project: frappe/frappe
Python web framework under the ERPNext business software.

- What it does: A document such as an order owns the rows of its child tables. The API changes a row by locking and loading the parent, changing the row in it, and saving the parent, so the checks of the parent always run.
- Limits: The framework does not force this. The method db_set writes one field and skips the validation, with only a warning in its description. The code does not use the name "aggregate root"; that is our reading.
- The parent is locked, the row is changed inside it, and only the parent is saved. https://github.com/frappe/frappe/blob/b3d482c58b48/frappe/client.py#L742-L761
- The way around the root that still exists. https://github.com/frappe/frappe/blob/b3d482c58b48/frappe/model/document.py#L2378-L2383
- 2026-12-03 (pull request, merged): "Update child rows over REST through their parent." Before this change, some API routes saved the row first and the parent afterwards. Our reading is that one missed route is enough to get around the rules of the root. https://github.com/frappe/frappe/pull/48843

## Problem
Complex domain models contain interrelated entities whose business rules span multiple objects. When any caller can modify internal state of child entities directly, invariants that depend on coordinated values across several objects cannot be reliably enforced.

## How it works
Identify clusters of entities and value objects that share business invariants requiring atomic consistency. Designate one entity in each cluster as the aggregate root -- the single point of entry through which all external interactions pass. The root validates invariants before and after every state change. External code never holds direct object references to child entities; it interacts exclusively with the root via its public methods. Persistence operations (load, save, delete) apply at the aggregate level, treating the entire cluster as one atomic unit.

## Fits when
- Domain model contains entities with tightly coupled relationships sharing business invariants that require atomic consistency
- Multiple concurrent users modify related data and you need clearly scoped optimistic or pessimistic locking
- Building microservices and need to identify natural service decomposition boundaries
- Business rules involve state transitions or calculations across multiple child entities such as order totals matching the sum of line items

## Leave it out when
- Simple CRUD applications wrapping a database with no complex invariants where a transaction script suffices
- Read-heavy query models where the CQRS read side bypasses aggregates entirely
- All entities have independent lifecycles with no shared invariants so forcing them into an aggregate adds needless coupling
- Early prototyping or exploration phases where the domain is not yet well understood

## Costs
- Identifying correct aggregate boundaries requires deep domain understanding and often multiple design iterations
- Business processes spanning multiple aggregates require domain events, sagas, or process managers, adding infrastructure complexity
- All access through the root adds method indirection even for simple child entity operations
- Developers unfamiliar with the pattern sometimes concentrate all logic in the root instead of delegating to child entities, creating bloated god objects

## Instead of it
- [Active Record](active-record.md): Take plain records that save themselves when each row can be checked alone and no rule covers several rows.

## Needs
- [Bounded Context](bounded-context.md): Define explicit boundaries around cohesive subdomains so each context owns its ubiquitous language, domain model, and data schema, enabling autonomous evolution and clear integration contracts.

## Special form of
- [Domain Model](domain-model.md): Encapsulate business logic within an object model whose classes mirror real-world domain concepts, distributing behavior and data across interconnected entities.

## Does not go with
- [Active Record](active-record.md): Wrap a database table row in a domain object that combines data access and business logic, mapping each class to a table and each instance to a row.

## Often used together in the pages
[Model-View-Controller](model-view-controller.md), [Active Record](active-record.md), [Domain Model](domain-model.md), [Service Layer](service-layer.md), [Transaction Script](transaction-script.md), [Task Queues](task-queues.md)
