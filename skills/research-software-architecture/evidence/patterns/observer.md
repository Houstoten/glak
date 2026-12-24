# Observer

Define a one-to-many dependency so that when a subject changes state, all registered observers are automatically notified and updated, enabling loose coupling and dynamic subscription.

Also called: Publish-Subscribe (in-process), Dependents, Event-Subscriber, Listener

## Seen in these pages
- [Let parts of one application call each other directly, or through events](../direct-calls-or-events.md): The form of events inside one process. Listeners register for an event and are called one after another, as in both examples.
- [Choose how to organise the code of a game](../structure-a-game.md): Lets a part report that something happened, such as "coin collected", without knowing who listens. Godot calls this a signal.
- [Animate a web page without slowing it down](../animate-a-web-page-without-slowing-it.md): Listens to three signals, which are the element in view, the tab hidden and the reduced motion setting. Each can change while the page is open.
- [Break a circular dependency between modules or services](../break-a-circular-dependency.md): The lower part keeps a list of registered parts and calls each one, without knowing their names. Grafana's folder service does this when a folder is deleted together with its alert rules.
- [Keep a running system matching its declared state](../reconcile-desired-state.md): Watches for changes, so the loop reacts in moments and does not wait for the next full pass.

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

## Instead of it
- [Chain of Responsibility](chain-of-responsibility.md): Decouple request senders from receivers by passing requests along a chain of handlers, where each handler either processes the request or forwards it to the next.
- [Domain Event](domain-event.md): Capture meaningful state changes within domain aggregates as immutable event objects, enabling decoupled side-effect handling and cross-boundary communication.
- [Mediator](mediator.md): Define an intermediary object that encapsulates how a set of objects interact, promoting loose coupling by preventing direct references between colleagues and centralizing their coordination logic.
- [Proxy](proxy.md): Provide a surrogate or placeholder for another object to control access, manage lifecycle, or add cross-cutting behavior without altering the real subject's interface or implementation.

## Often used together in the pages
[Dependency Injection](dependency-injection.md), [Domain Event](domain-event.md), [Idempotent Operations](idempotent-operations.md), [Outbox Pattern](outbox.md), [Finite State Machine](finite-state-machine.md), [Fixed Time Step](fixed-time-step.md)
