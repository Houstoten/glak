# Facade

Provide a unified, simplified interface to a complex subsystem, shielding clients from internal dependencies and reducing coupling between consumers and the subsystem's many classes.

Also called: Wrapper Interface, Simplified Interface

## Seen in these pages
- [Decide which part of the code may use which other part](../limit-what-parts-may-import.md): The one public file of a part, such as api.py. Other parts use it and never the files behind it.
- [Add a feature to messy code, or split a huge file, without breaking it](../add-a-feature-to-messy-code.md): Keeps the old public names in one place and forwards them to the new files. Needed when callers cannot all change together, such as plugins, other repositories or open branches.
- [Split a huge file, class or function](../split-a-huge-file-or-function.md): Keeps the old file or class as the public door that passes names or calls to the new parts, so callers do not change at once.

## Problem
Complex subsystems contain numerous interdependent objects that must be initialized in specific sequences, configured with correct parameters, and coordinated carefully. Client code that interacts directly with these subsystem classes becomes tightly coupled to implementation details, making it fragile, hard to test, and expensive to maintain.

## How it works
Introduce a facade class that wraps the subsystem and exposes only the operations clients actually need. The facade delegates requests to the appropriate subsystem objects, manages their initialization and lifecycle, and translates between the client's simplified view and the subsystem's full API. Subsystem classes remain unaware of the facade — they continue to operate and collaborate directly with each other. The facade adds no domain logic; it orchestrates existing subsystem capabilities through a convenient, coarse-grained interface.

## Fits when
- Subsystem has many interdependent classes and clients only need a fraction of the functionality
- Need to decouple client code from complex third-party libraries or legacy systems
- Building layered architectures where each layer communicates through well-defined entry points
- Want to provide a simple default interface while still allowing direct subsystem access for advanced cases

## Leave it out when
- Subsystem is already simple with a clean narrow API
- All clients need full access to every subsystem feature making the facade a redundant pass-through
- Performance-critical hot paths where even one extra indirection layer is unacceptable
- Single subsystem class already provides sufficient abstraction on its own

## Costs
- Risk of the facade becoming a god object if it aggregates too many responsibilities
- May limit power users who need direct access to granular subsystem capabilities
- Adds an indirection layer that can obscure which subsystem classes are actually used
- Multiple facades may be needed as the subsystem grows increasing maintenance overhead

## Instead of it
- [Adapter](adapter.md): Convert the interface of an existing class into a different interface that clients expect, enabling collaboration between components with incompatible interfaces without modifying their source code.
- [Mediator](mediator.md): Define an intermediary object that encapsulates how a set of objects interact, promoting loose coupling by preventing direct references between colleagues and centralizing their coordination logic.

## Often used together in the pages
[Architecture Fitness Function](architecture-fitness-function.md), [Dependency Injection](dependency-injection.md), [Layered Architecture](layered-architecture.md), [Modular Monolith](modular-monolith.md), [Architecture Decision Records](architecture-decision-records.md), [Bounded Context](bounded-context.md)
