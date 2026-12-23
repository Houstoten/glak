# Command

Encapsulate a request as a standalone object binding receiver, action, and arguments, enabling parameterized invocation, queued execution, undo/redo, and uniform cross-cutting decoration.

Also called: Action, Transaction, Command Object

## Problem
When multiple entry points — buttons, menus, keyboard shortcuts, API endpoints — need to trigger the same business operation, direct coupling between each invoker and the receiver duplicates logic and creates fragile dependencies. Adding a new entry point requires wiring it directly to the receiver, violating the Open/Closed Principle.

## How it works
Extract each operation into a concrete command class that implements a shared Command interface with an execute method and, optionally, an undo method. The command object encapsulates a reference to the receiver, the method to invoke, and all required arguments. An Invoker holds and triggers commands without knowing the receiver or the operation details.

## Fits when
- Multiple UI elements or API endpoints must trigger the same business operation
- Operations must support undo/redo via a reversible history stack
- Requests need to be queued, scheduled, or executed at a later time
- Operations must be logged or replayed for audit or crash recovery

## Leave it out when
- Only a single invoker calls a single receiver with no undo, queuing, or logging needs
- The language supports first-class functions and closures that eliminate the need for command classes
- The number of operations is small and stable, making the extra abstraction unjustified
- Performance-critical hot paths where the indirection overhead is unacceptable

## Costs
- Introduces an extra abstraction layer between every invoker and receiver
- Each operation becomes a separate class, increasing the total class count
- Undo history stack consumes memory proportional to the number of stored commands
- Overkill for simple direct calls with no need for queuing, undo, or decoration

## Instead of it
- [Event Sourcing](event-sourcing.md): Take it when you must store what happened for good and rebuild state from it. A command is a request and can still fail.
- [Strategy](strategy.md): Define a family of interchangeable algorithms, encapsulate each behind a common interface, and allow runtime selection so the algorithm varies independently of the clients that use it.
- [Domain Event](domain-event.md): Capture meaningful state changes within domain aggregates as immutable event objects, enabling decoupled side-effect handling and cross-boundary communication.

## Often used together in the pages
[Fixed Time Step](fixed-time-step.md), [Seeded Randomness](seeded-randomness.md), [Component-Based Architecture](component-based-architecture.md), [Entity Component System](entity-component-system.md), [Layered Architecture](layered-architecture.md), [Plugin Architecture](plugin-architecture.md)
