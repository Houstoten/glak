# Active Record

Wrap a database table row in a domain object that combines data access and business logic, mapping each class to a table and each instance to a row.

Also called: Active Record Pattern, ActiveRecord, Active Row

## Seen in these pages
- [Put business logic in controllers, services, models or the database](../where-business-logic-lives.md): Lets a model load and save itself. This is what makes the rich model choice short to write.

## Problem
Enterprise applications must persist domain objects to relational databases, yet the code that reads and writes rows has to live somewhere. Scattering raw SQL across procedural transaction scripts leads to duplication, inconsistency, and maintenance burden as the application grows.

## How it works
Place data access logic directly inside the domain object. Each class maps to a database table, each instance maps to a row, and each property maps to a column. The class exposes static finder methods for common queries (find by ID, find all, find by criteria), instance methods for persistence (save, update, delete), and domain-specific business logic methods. Construction helpers build instances from SQL result sets. The isomorphic mapping between object fields and table columns is the defining structural characteristic.

## Fits when
- Simple to moderate domain logic with predominantly CRUD operations
- Greenfield applications where database schema and domain model can be designed together
- MVPs, prototypes, and proof-of-concept projects where speed outweighs architectural purity
- Forms-over-data applications such as admin panels, content management, and line-of-business CRUD

## Leave it out when
- Complex domain logic requiring rich object hierarchies, inheritance, or polymorphism
- Legacy or externally-imposed database schemas where table structure differs from the desired object model
- Systems requiring sophisticated query optimization for reporting, analytics, or aggregation-heavy workloads
- Applications where testability is a first-class architectural requirement demanding isolated unit tests

## Costs
- Violates Single Responsibility Principle by merging persistence, validation, relationship loading, and business logic in one class
- Unit testing domain logic without a database is nearly impossible because persistence behavior is inherited, not composed
- Navigating object relationships triggers implicit database queries, creating N+1 query problems under nested iteration
- Without explicit transaction management, concurrent read-modify-write cycles silently overwrite each other (lost updates)

## Instead of it
- [Repository](repository.md): Mediate between the domain and data mapping layers using a collection-like interface for accessing and persisting aggregate roots, decoupling domain logic from persistence infrastructure.
- [Domain Model](domain-model.md): Encapsulate business logic within an object model whose classes mirror real-world domain concepts, distributing behavior and data across interconnected entities.
- [Data Transfer Object](data-transfer-object.md): Carry data across process or network boundaries in a single coarse-grained container, reducing remote call overhead and decoupling internal domain models from external API contracts.
- [Service Layer](service-layer.md): Define an application boundary with a service layer that coordinates use-case responses, manages transactions, and delegates domain logic to domain objects.
- [Data Mapper](data-mapper.md): Use a separate layer to move data between objects and tables, so that the objects contain business code and do not know how they are stored.
- [Aggregate Root](aggregate-root.md): Designate a single root entity as the sole entry point for all mutations within a cluster of related domain objects, enforcing transactional consistency and business invariants atomically.

## Does not go with
- [Hexagonal Architecture](hexagonal-architecture.md): Isolate core logic from infrastructure by defining technology-agnostic ports and pluggable adapters, enabling the system to be driven equally by users, tests, APIs, or batch scripts.
- [Clean Architecture](clean-architecture.md): Organize code into concentric layers with strictly inward-pointing dependencies, placing business logic at the center and pushing frameworks, databases, and delivery mechanisms to the periphery.
- [CQRS](cqrs.md): Separate read and write operations into distinct models, allowing each to be optimized, scaled, and evolved independently.
- [Database per Service](database-per-service.md): Assign each microservice its own private data store, ensuring loose coupling, independent deployability, and technology autonomy at the persistence layer.

## Often used together in the pages
[Model-View-Controller](model-view-controller.md), [Aggregate Root](aggregate-root.md), [Domain Model](domain-model.md), [Service Layer](service-layer.md), [Transaction Script](transaction-script.md), [Task Queues](task-queues.md)
