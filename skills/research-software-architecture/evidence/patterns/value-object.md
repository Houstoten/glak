# Value Object

Model identity-less domain concepts as immutable objects whose equality is determined entirely by the values of their constituent properties, eliminating aliasing bugs and primitive obsession.

Also called: Whole Value, DDD Value Object, Immutable Value

## Seen in these pages
- [Sell in more countries, currencies and languages](../sell-in-more-countries.md): Keeps an amount and its currency together as one exact value. Adding two currencies is an error.
- [Check input and data from outside systems](../validate-input-at-the-edges.md): Gives a checked value its own type, such as an email address or a money amount, so later code cannot receive an unchecked one by mistake.

## Problem
Many domain concepts lack inherent identity. An address, a monetary amount, a date range, or a coordinate pair are defined by what they contain, not by any unique identifier. Without Value Objects, developers scatter primitive types (strings, decimals, integers) across the codebase, a code smell known as primitive obsession.

## How it works
Model identity-less concepts as immutable objects whose equality is based on structural comparison of all constituent properties. Construction enforces all domain invariants through factory methods or constructor guards, ensuring the object can never exist in an invalid state. When a change is needed, a new instance replaces the old one entirely rather than mutating in place.

## Fits when
- Small compound objects such as money (amount plus currency), addresses, coordinates, date ranges, email addresses, and phone numbers
- Replacing primitive types with domain-meaningful types to eliminate primitive obsession
- Concepts where two instances with the same field values should be treated as equal and interchangeable
- Objects that can be freely shared and passed without identity tracking

## Leave it out when
- When the object requires a unique identity tracked across its lifecycle — use an Entity instead
- When the object must be independently persisted, queried, and referenced by a primary key
- When mutation is frequent and object creation overhead is prohibitive, such as real-time simulation coordinates updated sixty times per second
- When the concept has a meaningful lifecycle with state transitions — use an Entity or Aggregate

## Costs
- Object creation overhead — every change allocates a new instance, which can impact performance for complex or high-frequency modifications
- Increased class count — introducing a Value Object for each domain concept adds to the overall number of types in the codebase
- Persistence complexity — ORMs traditionally expect identity-based entities, so Value Objects require special mapping such as owned types, embeddable annotations, or complex types
- Language limitations — some languages lack built-in support for value equality semantics, requiring manual implementation that external libraries may not honor

## Instead of it
- [Data Transfer Object](data-transfer-object.md): Carry data across process or network boundaries in a single coarse-grained container, reducing remote call overhead and decoupling internal domain models from external API contracts.

## Does not go with
- [Active Record](active-record.md): Wrap a database table row in a domain object that combines data access and business logic, mapping each class to a table and each instance to a row.

## Often used together in the pages
[Timeout](timeout.md), [Expand-Contract Migration](expand-contract-migration.md), [Feature Toggle](feature-toggle.md), [Adapter](adapter.md), [Strategy](strategy.md), [Internationalization](internationalization.md)
