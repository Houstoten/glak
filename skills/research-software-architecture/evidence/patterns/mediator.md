# Mediator

Define an intermediary object that encapsulates how a set of objects interact, promoting loose coupling by preventing direct references between colleagues and centralizing their coordination logic.

Also called: Controller, Coordinator, Hub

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
