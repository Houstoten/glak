# Strategy

Define a family of interchangeable algorithms, encapsulate each behind a common interface, and allow runtime selection so the algorithm varies independently of the clients that use it.

Also called: Policy, Strategy Pattern

## Seen in these pages
- [Merge duplicated code or leave the copies](../merge-or-keep-duplicated-code.md): Shares the common steps and passes in the part that differs. Useful when the differences are few and clear.
- [Tell people about events without flooding them](../notify-people-without-flooding-them.md): One decision step takes the event, the person's settings and their recent activity, and answers for each channel - now, later or not at all. Each channel has its own sender behind it.
- [Replace a pile of conditions or business rules](../replace-a-pile-of-conditions.md): One class or function for each case, with the same methods. The choice is made once. Fits when several operations differ by the same case.
- [Sell in more countries, currencies and languages](../sell-in-more-countries.md): Chooses the tax calculation for a market. It is needed when some markets use your own table and others an outside tax service.

## Problem
When a class must perform an operation using different algorithms — such as sorting, routing, pricing, or validation — naive implementations embed all variants inside the class using conditional logic. As new variants are added the class becomes bloated, fragile, and hard to test. Each change risks breaking unrelated algorithms.

## How it works
Extract each algorithm into its own class (a concrete strategy) that implements a shared interface (the strategy interface). The original class (the context) holds a reference to a strategy object and delegates the algorithmic work through that interface. Clients create the desired strategy and inject it into the context via a constructor or setter. At runtime the strategy can be swapped without modifying the context, enabling flexible behavior composition through object composition rather than inheritance.

## Fits when
- Multiple algorithm variants are needed within an object with runtime switching
- A class defines many behaviors expressed as conditional statements
- An algorithm uses internal data that clients should not be exposed to
- Multiple similar classes differ only in the way they execute some behavior

## Leave it out when
- Only a few algorithms exist and they rarely change
- Algorithm selection is static and known at compile time
- The language supports first-class functions and lambdas that eliminate the need for class hierarchy
- The additional abstraction adds complexity that outweighs the flexibility gained

## Costs
- Increases object count since each algorithm becomes a separate class
- Clients must understand the differences between strategies to choose correctly
- Overkill when only two or three algorithms exist and rarely change
- Communication overhead when the interface passes data a strategy does not need

## Instead of it
- [Chain of Responsibility](chain-of-responsibility.md): Decouple request senders from receivers by passing requests along a chain of handlers, where each handler either processes the request or forwards it to the next.
- [Command](command.md): Encapsulate a request as a standalone object binding receiver, action, and arguments, enabling parameterized invocation, queued execution, undo/redo, and uniform cross-cutting decoration.
- [Decorator](decorator.md): Attach additional responsibilities to an object dynamically by wrapping it in decorator objects sharing the same interface, providing a flexible alternative to subclassing.
- [State](state.md): Allow an object to alter its behavior when its internal state changes by delegating state-specific work to discrete state objects behind a common interface.
- [Template Method](template-method.md): Define the skeleton of an algorithm in a base class method, deferring specific steps to subclasses so they can customize behavior without altering the overall algorithm structure.

## Often used together in the pages
[Expand-Contract Migration](expand-contract-migration.md), [Idempotent Operations](idempotent-operations.md), [Bounded Context](bounded-context.md), [Architecture Fitness Function](architecture-fitness-function.md), [Retry](retry.md), [Pessimistic Locking](pessimistic-locking.md)
