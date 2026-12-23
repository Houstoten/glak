# Abstract Factory

Provide an interface for creating families of related objects without specifying their concrete classes, ensuring that products created together are compatible.

Also called: Kit, Abstract Factory Pattern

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
