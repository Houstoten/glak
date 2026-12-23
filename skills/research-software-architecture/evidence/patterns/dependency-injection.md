# Dependency Injection

Supply an object's dependencies externally through its constructor or setter rather than letting it create them internally, decoupling classes from concrete implementations and enabling testability.

Also called: DI Container, Service Container, Composition Root, DI, Constructor Injection, IoC Container

## Seen in these pages
- [Choose a mix of unit, integration and end-to-end tests, and keep it stable and fast](../choose-a-mix-of-tests.md): Passes the clock, database and outside clients into the code, so that more behaviour can be tested at a cheap level.
- [Let parts of one application call each other directly, or through events](../direct-calls-or-events.md): Gives a part the interfaces it calls directly, so that each dependency is visible. Grafana replaced its request bus with this.
- [Add a feature to messy code, or split a huge file, without breaking it](../add-a-feature-to-messy-code.md): Passes the clock, database, sender or shared state into an extracted part, so its needs are visible and it can be tested alone.
- [Add tests to code that nobody understands before changing it](../add-tests-to-code-nobody-understands.md): Lets a test pass in a fixed clock, fixed random values and a fake sender. This often needs one small, careful change in the old code first.
- [Break a circular dependency between modules or services](../break-a-circular-dependency.md): The lower part declares a small interface and receives an implementation at start-up. The code dependency then points one way, although calls go both ways at run time.
- [Keep parallel jobs, their data and their costs apart](../keep-parallel-jobs-and-their-costs-apart.md): Passes the job object explicitly, so that no function has to look for the current job in shared state.
- [Split a huge file, class or function](../split-a-huge-file-or-function.md): Passes the database, clock or other services into a separated part, so it can be tested without the rest.
- [Test code that needs a database or an outside service](../test-code-that-needs-a-database-or-service.md): Passes the database connection, service client, clock and random source into the code, so that a test can supply its own.

## Problem
When classes directly instantiate their own dependencies using constructors or static factories, the code becomes tightly coupled to specific implementations. Replacing an implementation requires modifying the dependent class. If a dependency has its own dependencies, configuration code scatters across the application.

## How it works
Separate dependency creation from dependency usage through three mechanisms. First, define abstractions such as interfaces or base classes for all dependencies. Second, register concrete implementations in a service container or assembler. Third, inject the appropriate implementation into the dependent class via its constructor, setter method, or interface method. A dedicated injector component, also called an assembler, container, or provider, takes responsibility for constructing object graphs, resolving dependencies, and managing their lifetimes.

## Fits when
- Enterprise applications with complex dependency graphs requiring modularity and testability
- Systems designed for multiple deployment configurations such as dev, staging, production, or multi-tenant environments
- Components or libraries intended for reuse across multiple applications
- Applications following SOLID principles, particularly the Dependency Inversion Principle

## Leave it out when
- Simple scripts or throwaway prototypes where the overhead of interfaces and containers adds no value
- Applications with trivial dependency graphs of one or two dependencies with no expected changes
- Performance-critical hot paths where container resolution overhead matters such as game loops or signal processing
- Small utility classes or value objects that have no external dependencies

## Costs
- Large systems require extensive container configuration and managing hundreds of registrations becomes a maintenance burden
- Inversion of control makes stack traces harder to follow and runtime errors from missing registrations replace compile-time errors
- Developers must understand container concepts, lifetime scopes, and injection patterns before being productive
- Classes with many dependencies develop unwieldy constructors, often signaling Single Responsibility Principle violations

## Instead of it
- [Lazy Activation](lazy-activation.md): Starting a part is slow and many users never need it.
- [Singleton](singleton.md): Ensure a class produces exactly one instance throughout the application lifetime and provide a globally accessible entry point with lazy initialization.
- [Abstract Factory](abstract-factory.md): Provide an interface for creating families of related objects without specifying their concrete classes, ensuring that products created together are compatible.
- [Factory Method](factory.md): Define an interface for creating objects in a superclass, allowing subclasses to determine which concrete class to instantiate, decoupling client code from specific product implementations.
- [Mediator](mediator.md): Define an intermediary object that encapsulates how a set of objects interact, promoting loose coupling by preventing direct references between colleagues and centralizing their coordination logic.

## Often used together in the pages
[Architecture Fitness Function](architecture-fitness-function.md), [Consumer-Driven Contract Testing](consumer-driven-contract-testing.md), [Integration Testing](integration-testing.md), [Domain Event](domain-event.md), [Observer](observer.md), [Outbox Pattern](outbox.md)
