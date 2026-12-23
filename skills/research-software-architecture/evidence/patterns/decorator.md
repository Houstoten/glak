# Decorator

Attach additional responsibilities to an object dynamically by wrapping it in decorator objects sharing the same interface, providing a flexible alternative to subclassing.

Also called: Wrapper, Smart Proxy

## Problem
When extending object behavior through inheritance, the class hierarchy suffers from combinatorial explosion. Each new feature combination demands a new subclass, and inheritance is static — set at compile time, applying to entire classes rather than individual instances.

## How it works
Use recursive composition instead of inheritance. Define a Component interface shared by both the concrete object and any decorator wrappers. Each decorator holds a reference to a Component, delegates base operations to the wrapped object, and adds behavior before or after delegation. Clients compose behavior at runtime by nesting decorators around a core object in any order and combination. Because every decorator implements the same Component interface, clients treat decorated and undecorated objects identically — the pattern is fully transparent.

## Fits when
- Need to assign behaviors to individual objects at runtime without affecting others
- Subclassing is impractical due to too many feature combinations or sealed classes
- Business logic needs composable layers such as validation logging caching encryption
- Cross-cutting concerns like transactions security or compression wrap core logic

## Leave it out when
- Simple single-feature extension where a single subclass suffices
- Only one or two fixed feature combinations making subclassing simpler
- Performance-critical hot paths where delegation chain overhead is unacceptable
- Need to frequently inspect or remove specific decorators from the middle of a stack

## Costs
- Difficult to remove a specific decorator from the middle of a wrapper stack
- Decorator execution order may affect observed behavior leading to subtle bugs
- Many small similar wrapper objects can complicate debugging and configuration
- Type identity is lost as a decorated object is not type-identical to the original

## Instead of it
- [Proxy](proxy.md): Take it when the wrapper decides whether or when the real object is used, and does not only add to it.
- [Middleware](middleware.md): Take the chain that your web framework already offers when the extra work is per request.
- [Adapter](adapter.md): Convert the interface of an existing class into a different interface that clients expect, enabling collaboration between components with incompatible interfaces without modifying their source code.
- [Chain of Responsibility](chain-of-responsibility.md): Decouple request senders from receivers by passing requests along a chain of handlers, where each handler either processes the request or forwards it to the next.
- [Hooks Pattern](hooks-pattern.md): Extract and reuse stateful logic in function-based UI components through composable primitives managing state, effects, and lifecycle without class inheritance or wrapper hierarchies.
- [Strategy](strategy.md): Define a family of interchangeable algorithms, encapsulate each behind a common interface, and allow runtime selection so the algorithm varies independently of the clients that use it.
