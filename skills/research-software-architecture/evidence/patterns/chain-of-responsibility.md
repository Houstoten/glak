# Chain of Responsibility

Decouple request senders from receivers by passing requests along a chain of handlers, where each handler either processes the request or forwards it to the next.

Also called: CoR, Chain of Command, Responsibility Chain

## Seen in these pages
- [Replace a pile of conditions or business rules](../replace-a-pile-of-conditions.md): An ordered list of rules, where the first that fits decides. Fits when the order is part of the rule and must be visible.

## In a real project: django/django
Django, a Python web framework.

- What it does: A login goes through a list of authentication backends in order. A backend returns a user, returns nothing so that the next one is asked, or raises an error that stops the whole chain.
- Limits: The handlers do not hold a link to the next one, as in the textbook. A loop calls them, which makes the order visible in one setting. If nobody accepts, the login fails and a signal is sent.
- The three results of a handler: next one, accept, or stop. https://github.com/django/django/blob/bb4be85f88aa/django/contrib/auth/__init__.py#L128-L144
- 2012-11-17 (commit): "to completely stop the authentication chain" "I do not know" and "no" are different answers. Our reading: without the second one, a user blocked by one backend can still be accepted by a later one. https://github.com/django/django/commit/1520748dac95

## Problem
When a system must route incoming requests to one of several potential handlers, hardcoding the dispatching logic ties the sender to specific receiver classes. Adding a new handler forces modification of the existing dispatcher, violating the Open/Closed Principle.

## How it works
Encapsulate each processing step in a standalone handler object that implements a common interface with two capabilities: process the request and hold a reference to the next handler in the chain. Each concrete handler inspects the incoming request and decides whether to handle it, forward it to the successor, or do both. A client assembles the chain by linking handlers in the desired order and submits requests to the first handler.

## Fits when
- Multiple objects may handle a request but the handler is not known beforehand
- Processing steps must execute in a specific configurable order
- Handler set and ordering need to change at runtime without redeployment
- Building middleware pipelines or filter chains for HTTP or messaging frameworks

## Leave it out when
- Each request is always handled by one known handler making direct dispatch simpler
- Only one or two handlers exist with no expectation of growth
- Strict guaranteed handling is required and catch-all semantics are unacceptable
- Performance-critical hot paths where chain traversal overhead is unacceptable

## Costs
- Requests may go unhandled if no handler in the chain accepts them and no catch-all exists
- Long chains introduce latency proportional to the number of handlers traversed
- Debugging request flow through multiple handlers is harder than tracing a direct call
- No compile-time guarantee that a request will be handled by any specific handler

## Instead of it
- [Decorator](decorator.md): Take it when every layer must run and add something, and none should end the search.
- [Strategy](strategy.md): Take it when you know before the call which one handler is right.
- [Handoff](handoff.md): Transfer full conversational control from one AI agent to a specialized peer agent at runtime, enabling dynamic multi-agent routing without a centralized orchestrator retaining ownership.
- [Observer](observer.md): Define a one-to-many dependency so that when a subject changes state, all registered observers are automatically notified and updated, enabling loose coupling and dynamic subscription.
- [Finite State Machine](finite-state-machine.md): Model an entity as occupying one of a finite set of named states with well-defined transitions triggered by events, replacing conditional spaghetti with a declarative behavior description.

## Often used together in the pages
[Audit Log](audit-log.md), [Optimistic Concurrency Control](optimistic-concurrency-control.md), [Factory Method](factory.md), [Finite State Machine](finite-state-machine.md), [Strategy](strategy.md), [Idempotent Operations](idempotent-operations.md)
