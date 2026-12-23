# Mediator

Define an intermediary object that encapsulates how a set of objects interact, promoting loose coupling by preventing direct references between colleagues and centralizing their coordination logic.

Also called: Controller, Coordinator, Hub

## Seen in these pages
- [Let parts of one application call each other directly, or through events](../direct-calls-or-events.md): The Grafana example on that page is the move away from a central bus that passed on requests.

## In a real project: material-components/material-components-android
User interface components for Android, by Google.

- What it does: A row of tabs and a swipeable pager must show the same page. A third object listens to both and updates the other one, so neither widget contains code about its partner.
- Limits: It connects exactly two widgets and has one job. The caller must detach it before the adapter is replaced, or it keeps listening to the old one.
- All links between the two widgets are made in one method. https://github.com/material-components/material-components-android/blob/3271f491bca4/lib/java/com/google/android/material/tabs/TabLayoutMediator.java#L111-L142

## In a real project: grafana/grafana
Grafana, a dashboard and observability platform with a Go backend.

- What it does: It used a central bus for requests between services: the caller sent a message, and the bus found the handler by the name of the message type. Grafana removed this and now calls interfaces directly.
- Limits: This is the removed code. A general bus for all requests is much wider than a mediator for a few known objects. Events for things that already happened stayed.
- The handler is found at run time. A missing handler is an error during the request, not in the build. https://github.com/grafana/grafana/blob/65e60759fb35/pkg/bus/bus.go#L95-L127
- 2022-01-17 (issue): "This should increase the type safety of the backend and enable further refactoring." The reason the authors give for replacing the bus with dependency injection and direct method calls. https://github.com/grafana/grafana/issues/44130

## Problem
As a system grows, the network of dependencies between collaborating objects becomes increasingly tangled. Each component communicates directly with many peers, producing a dense web of cross-references where the connection count grows quadratically (n*(n-1)/2).

## How it works
Introduce a mediator object that sits at the center of all interactions. Each component (colleague) holds a reference only to the mediator interface, never to other colleagues. When a component needs to trigger cross-component behavior, it notifies the mediator about the event through a standardized notification method. The mediator encapsulates the interaction protocol — the rules governing how components coordinate — and routes notifications to the appropriate recipients.

## Fits when
- Objects communicate in well-defined but complex ways, producing interdependencies that are unstructured and difficult to understand
- Reusing an object is difficult because it refers to and communicates with many other objects
- Behavior distributed across several classes should be customizable without extensive subclassing
- UI frameworks where form elements, dialogs, or panels need coordinated behavior

## Leave it out when
- Only 2-3 objects need to interact — the overhead of a mediator is not justified for simple graphs
- Tight coupling is caused by poor domain modeling rather than inherent interaction complexity — fix the model first
- Interaction logic is genuinely simple and unlikely to change — adding a mediator violates YAGNI
- Compile-time dependency verification is critical — the mediator's runtime dispatch hides missing handlers

## Costs
- God Object risk — the mediator can evolve into an overly complex monolith accumulating all interaction logic, becoming the hardest class to maintain
- Performance overhead — every interaction routes through an additional indirection layer, though overhead is typically negligible for application-level use
- Hidden dependency graph — a generic mediator interface masks compile-time visibility into actual dependencies, resembling the Service Locator anti-pattern
- Interface Segregation Principle violation — a generic Send() method forces classes to depend on the entire domain's command/query surface through a single entry point

## Instead of it
- [Observer](observer.md): Take it when one object announces a change and does not care who reacts.
- [Dependency Injection](dependency-injection.md): Take direct calls through an injected interface when one part simply needs an answer from another.
- [Facade](facade.md): Provide a unified, simplified interface to a complex subsystem, shielding clients from internal dependencies and reducing coupling between consumers and the subsystem's many classes.
- [Publish-Subscribe](publish-subscribe.md): Decouple event producers from consumers by routing messages through a broker that fans out each published message to all interested subscribers asynchronously.

## Often used together in the pages
[Event-Driven Architecture](event-driven-architecture.md), [Dependency Injection](dependency-injection.md), [Domain Event](domain-event.md), [Observer](observer.md), [Service Layer](service-layer.md), [Idempotent Operations](idempotent-operations.md)
