# Abstract Factory

Provide an interface for creating families of related objects without specifying their concrete classes, ensuring that products created together are compatible.

Also called: Kit, Abstract Factory Pattern

## In a real project: django/django
Django, a Python web framework that supports several databases.

- What it does: Each database has one wrapper class that names a matching set of classes for SQL operations, features, inspection and schema changes. The base class creates them, so parts for PostgreSQL and MySQL are not mixed.
- Limits: There is no separate factory object with one method per product. The connection itself is the factory, and the family is a list of class attributes.
- The base class creates the family without knowing the database. https://github.com/django/django/blob/bb4be85f88aa/django/db/backends/base/base.py#L114-L119
- The family for PostgreSQL in one place. https://github.com/django/django/blob/bb4be85f88aa/django/db/backends/postgresql/base.py#L181-L187
- 2016-09-08 (commit): "Added DatabaseWrapper class attributes to ease subclassing." With attributes, someone who extends a backend can replace one member of the family and keep the rest. https://github.com/django/django/commit/7ca3b391b611

## Problem
When a system must work with multiple families of related products, direct instantiation of concrete classes scatters variant-specific construction calls throughout the codebase. Without a coordinating mechanism, a client may accidentally combine products from different families, producing incoherent or subtly broken results.

## How it works
Introduce a level of indirection for object creation by defining abstract product interfaces for each product type in the family, concrete product classes per variant, and an abstract factory interface declaring creation methods for every product type. Each concrete factory implements all creation methods, returning the variant-appropriate concrete products. Client code receives a factory at initialization, typically selected once at application startup based on configuration or environment, and calls only abstract creation methods without ever referencing concrete classes.

## Fits when
- System must work with multiple families of related products and remain independent of their creation
- Products within a family must be used together to enforce compatibility constraints
- Runtime selection from among multiple product families is needed based on configuration or environment
- A class library of products should expose only interfaces, not implementations

## Leave it out when
- Only a single product type needs to be created with no family coordination required
- Product families are stable and unlikely to grow, making the abstraction overhead unjustified
- The system is simple enough that direct instantiation or a basic factory method suffices
- New product types within a family must be added frequently, as this operation is expensive with this pattern

## Costs
- Each new variant introduces a full set of concrete product classes plus a concrete factory class
- Adding a new product type to the family requires modifying the abstract factory interface and all implementations
- For simple creation scenarios with a single product family the pattern introduces unnecessary indirection
- Client code interacts with products through factories indirectly, reducing code transparency during debugging

## Instead of it
- [Builder](builder.md): Take it when you make one complex object step by step, not several objects that must match.
- [Dependency Injection](dependency-injection.md): Take it when the set is chosen once at start-up. The container can then supply the matching parts without a factory class.

## Special form of
- [Factory Method](factory.md): It creates several matching objects, where a factory creates one.
