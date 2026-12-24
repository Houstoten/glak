# Command

Encapsulate a request as a standalone object binding receiver, action, and arguments, enabling parameterized invocation, queued execution, undo/redo, and uniform cross-cutting decoration.

Also called: Action, Transaction, Command Object

## Seen in these pages
- [Choose how to organise the code of a game](../structure-a-game.md): Describes a player's action as data. The same action can come from a key, a computer player, a test, a replay or the network. Leave it out in a small action game.
- [Keep players in sync in a multiplayer game](../keep-players-in-sync.md): The client sends what the player wants to do, with a step number. It does not send results such as "I hit" or "I have 100 gold".
- [Split a huge file, class or function](../split-a-huge-file-or-function.md): Turns one very long function into a small class for one action. Local variables become fields, and the steps can then become methods. This can be a useful middle step.

## In a real project: rails/rails
Ruby on Rails, a web framework in Ruby.

- What it does: While a database migration is rolled back, each schema change is stored as data (name, arguments, block) and not run. Rails replaces each one with its opposite and reverses the order.
- Limits: Undo works only if the command holds enough information. Removing a column without its type cannot be reversed, and the undo brings back the column but not its data.
- A block of commands is collected and its order reversed. https://github.com/rails/rails/blob/0c9ce689a583/activerecord/lib/active_record/migration/command_recorder.rb#L86-L94
- A command is stored, or its opposite is looked up. Without an opposite, the rollback stops with a clear error. https://github.com/rails/rails/blob/0c9ce689a583/activerecord/lib/active_record/migration/command_recorder.rb#L125-L142
- 2026-06-13 (commit): "crashing with a cryptic error on rollback instead of raising the clear IrreversibleMigration" The check counted arguments and took an options list for the type. The missing information was noticed only during the rollback. Test the undo of each command, not only the command. https://github.com/rails/rails/commit/39ad8fefb288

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
