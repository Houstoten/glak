# Observer

Define a one-to-many dependency so that when a subject changes state, all registered observers are automatically notified and updated, enabling loose coupling and dynamic subscription.

Also called: Publish-Subscribe (in-process), Dependents, Event-Subscriber, Listener

## Problem
When a change in one object must propagate to an unknown or dynamically changing set of dependent objects, direct coupling between the source and every dependent creates rigid, hard-to-extend code. Adding a new dependent requires modifying the source, violating the Open/Closed Principle.

## How it works
Introduce a Subject (Publisher) that maintains a dynamic list of Observer (Subscriber) references and exposes subscribe, unsubscribe, and notify operations. When the subject's state changes, it iterates through its observer list and invokes a standardized update method on each observer. Observers self-register at runtime and receive either push notifications (subject sends change data) or pull notifications (observers query the subject after being notified).

## Fits when
- Changes to one object must propagate to an unknown or dynamic set of dependents
- An object must notify others without assumptions about their concrete types
- Building event handling systems, GUI frameworks, or MVC architectures
- The number and type of dependent objects must be configurable at runtime

## Leave it out when
- Dependents are fixed at compile time and known in advance (direct calls simpler)
- Only a single dependent exists making a direct callback sufficient
- Strict notification ordering is required (use Chain of Responsibility or Mediator)
- Extremely high update frequency with many observers causes performance concerns

## Costs
- Notification order across observers is undefined and non-deterministic
- Memory leaks if observers fail to unsubscribe (lapsed listener problem)
- Debugging difficulty due to implicit event chains that are hard to trace
- Performance degradation when a subject has a large number of observers
