# Dependency Injection

Supply an object's dependencies externally through its constructor or setter rather than letting it create them internally, decoupling classes from concrete implementations and enabling testability.

Also called: DI Container, Service Container, Composition Root, DI, Constructor Injection, IoC Container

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
