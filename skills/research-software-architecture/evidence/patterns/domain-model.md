# Domain Model

Encapsulate business logic within an object model whose classes mirror real-world domain concepts, distributing behavior and data across interconnected entities.

Also called: Rich Domain Model, Object-Oriented Domain Model, DDD Domain Model

## Seen in these pages
- [Put business logic in controllers, services, models or the database](../where-business-logic-lives.md): Keeps rules about one record, or a small group of records, next to their data.
- [Check input and data from outside systems](../validate-input-at-the-edges.md): Holds the business rules, which need current data or the current user and cannot be decided from the input alone.

## Problem
Enterprise systems accumulate business rules of escalating complexity across validations, calculations, state transitions, and cross-entity interactions. Procedural approaches such as Transaction Script scatter this logic across disconnected procedures, leading to duplication, tangled conditionals, and brittle code that resists change.

## How it works
Build an object-oriented model of the business domain where each class represents a meaningful concept — Order, Customer, Shipment, Policy — and encapsulates the data and behavior relevant to that concept. Entities carry identity and lifecycle, Value Objects capture descriptive attributes as immutable values, and Aggregates group related objects into consistency boundaries governed by an Aggregate Root. Domain Services host operations that span multiple entities without belonging to any single one. Domain Events broadcast significant state changes for decoupled side effects.

## Fits when
- Business domain has complex, evolving rules that benefit from object-oriented modeling
- Multiple entities interact with non-trivial validation, calculation, and state transition logic
- Domain experts actively collaborate with developers and need a shared conceptual model
- Long-lived enterprise systems where maintainability outweighs initial development velocity

## Leave it out when
- Simple CRUD applications with minimal business logic where Transaction Script suffices
- Short-lived or throwaway applications where ORM and mapping overhead is unjustified
- Data-centric applications organized around tabular transformations (Table Module fits better)
- Teams without OO experience or willingness to invest in learning DDD concepts

## Costs
- Steep learning curve for teams unfamiliar with OO modeling and DDD tactical patterns
- Over-engineering risk for simple CRUD domains where the mapping layer cost exceeds the benefit
- Object-relational impedance mismatch requires sophisticated persistence mapping (ORM, Data Mapper)
- Rich object graphs may introduce latency compared to direct procedural data access paths

## Instead of it
- [Active Record](active-record.md): Wrap a database table row in a domain object that combines data access and business logic, mapping each class to a table and each instance to a row.
- [Transaction Script](transaction-script.md): Write each business action as one function that checks the input, reads and changes the data, and commits, from top to bottom.

## Needs
- [Bounded Context](bounded-context.md): Define explicit boundaries around cohesive subdomains so each context owns its ubiquitous language, domain model, and data schema, enabling autonomous evolution and clear integration contracts.

## Often used together in the pages
[Model-View-Controller](model-view-controller.md), [Active Record](active-record.md), [Aggregate Root](aggregate-root.md), [Service Layer](service-layer.md), [Transaction Script](transaction-script.md), [Task Queues](task-queues.md)
