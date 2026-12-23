# Repository

Mediate between the domain and data mapping layers using a collection-like interface for accessing and persisting aggregate roots, decoupling domain logic from persistence infrastructure.

Also called: Repository Pattern, Collection-Oriented Repository, Persistence-Oriented Repository

## Seen in these pages
- [Structure a mobile app: modules, state, offline data and shared code](../structure-a-mobile-app.md): Stands between the logic and the data sources, so that a database or server call can change without changing screens.
- [Test code that needs a database or an outside service](../test-code-that-needs-a-database-or-service.md): Collects the queries for one kind of data. Test it on the real database, and give the rest of the code plain data.

## Problem
Direct coupling between domain logic and persistence infrastructure scatters query construction across the application, duplicates data access code, and entangles business rules with storage mechanics. Unit testing domain logic becomes impractical when persistence calls are embedded throughout service methods.

## How it works
Define a repository interface in the domain layer for each aggregate root, exposing collection-like semantics — add, remove, find — that hide all storage mechanics. Implement the interface in the infrastructure layer using the chosen persistence technology (ORM, document store, event store). The repository loads an aggregate from storage into memory, allows domain logic to modify it, then persists changes back through the same repository. Combine with Unit of Work to batch multiple repository operations into a single database transaction.

## Fits when
- Complex domain models with rich business logic and aggregate invariants
- Domain-Driven Design architectures with clearly defined aggregate boundaries
- Need to unit test domain logic independently of database infrastructure
- Systems with multiple storage backends or anticipated storage migration

## Leave it out when
- Simple CRUD applications with minimal domain logic and no aggregate boundaries
- Prototypes or MVPs where development speed outweighs architectural purity
- Read-heavy systems where direct query optimization matters more than aggregate persistence
- Small teams where the ORM already provides sufficient abstraction

## Costs
- Adds an abstraction layer that may be unnecessary for simple CRUD applications
- Risk of bloated interfaces when many specialized query methods accumulate
- Can become a pass-through layer over an ORM that already provides adequate abstraction
- Generic repository implementations may expose methods that violate aggregate API constraints

## Instead of it
- [Active Record](active-record.md): Wrap a database table row in a domain object that combines data access and business logic, mapping each class to a table and each instance to a row.

## Often used together in the pages
[Feature-First Organization](feature-first-organization.md), [Modular Monolith](modular-monolith.md), [Model-View-ViewModel](mvvm.md), [Offline-First Architecture](offline-first.md), [Unidirectional Data Flow](unidirectional-data-flow.md), [API Versioning](api-versioning.md)
