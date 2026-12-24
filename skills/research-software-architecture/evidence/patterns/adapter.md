# Adapter

Convert the interface of an existing class into a different interface that clients expect, enabling collaboration between components with incompatible interfaces without modifying their source code.

Also called: Wrapper, Translator

## Seen in these pages
- [Adopt a language, framework or library, or write it yourself](../adopt-a-framework-or-library.md): Puts your own small interface in front of the library, so that fewer files know about it. Use it where leaving would be expensive, not around every package.
- [Choose a ready-made model, adapt an open one, or train your own](../choose-a-model-or-train-your-own.md): Gives the feature one small interface, such as "classify this text", so that the option behind it can change.
- [Add tests to code that nobody understands before changing it](../add-tests-to-code-nobody-understands.md): Puts one thin layer around an outside service, so the test replaces that layer and not the logic you want to record.
- [Add types, a linter or strict checks to an old codebase step by step](../add-types-or-strict-checks-gradually.md): Puts a small typed wrapper around a library that has no types, so that unchecked values do not spread through your code.
- [Change a public API without breaking the programs that use it](../change-a-public-api-without-breaking-clients.md): Converts between the old form and one internal form at the edge, so the business code exists only once.
- [Connect an application to a language model and keep the model replaceable](../connect-an-app-to-language-models.md): Hides the request, reply, error and streaming format of one provider behind your own small interface.
- [Get data in a fixed form from a language model, and trust only what was checked](../get-reliable-structured-output-from-a-model.md): Hides how each provider takes a schema and reports a refusal. Needed with more than one provider.
- [Measure what each item, request or customer costs](../measure-what-each-item-or-customer-costs.md): One function or small proxy per paid service makes the call and records usage, so business code cannot forget it.
- [Sell in more countries, currencies and languages](../sell-in-more-countries.md): Changes amounts, addresses and country codes into the form that each payment, tax or delivery service expects.
- [Test code that needs a database or an outside service](../test-code-that-needs-a-database-or-service.md): Keeps all calls to one outside service behind a small interface in your own terms. This is the place to swap in a fake and to run contract checks.
- [Keep an outside API from leaking into the code](../wrap-a-third-party-api.md): One class per provider behind the same interface. Needed when there are really two providers.

## Problem
Systems frequently need to integrate components whose interfaces do not align. A third-party library, legacy subsystem, or external service provides the needed functionality but exposes methods, data formats, or calling conventions that differ from what the client code requires.

## How it works
Introduce an adapter class that implements the interface the client expects (the Target) while internally delegating to the incompatible component (the Adaptee). The adapter translates method signatures, data formats, and calling conventions so the client interacts only with the familiar Target interface. Two structural variants exist: Object Adapter uses composition — the adapter holds a reference to an adaptee instance and forwards translated calls; Class Adapter uses multiple inheritance — the adapter extends both target and adaptee simultaneously.

## Fits when
- Integrating a third-party library whose API does not match internal interfaces
- Wrapping legacy subsystems behind modern interfaces during incremental migration
- Enabling communication between services using different data formats such as XML and JSON or REST and gRPC
- Decoupling domain logic from infrastructure concerns like database drivers or message brokers

## Leave it out when
- Interfaces are already compatible or trivially alignable with a parameter rename
- Only one adaptee exists and the interface mismatch is minor enough to fix directly
- Performance-critical hot paths where the extra delegation hop is unacceptable
- Both sides are under your control and a shared interface can be designed upfront (use Bridge instead)

## Costs
- Introduces additional indirection and classes increasing cognitive complexity
- Class adapter variant tightly binds to a specific adaptee class and requires multiple inheritance
- Proliferation of adapter classes when many adaptees exist can become a maintenance burden
- Slight runtime overhead from delegation through the adapter layer

## Instead of it
- [Decorator](decorator.md): Attach additional responsibilities to an object dynamically by wrapping it in decorator objects sharing the same interface, providing a flexible alternative to subclassing.
- [Facade](facade.md): Provide a unified, simplified interface to a complex subsystem, shielding clients from internal dependencies and reducing coupling between consumers and the subsystem's many classes.
- [Proxy](proxy.md): Provide a surrogate or placeholder for another object to control access, manage lifecycle, or add cross-cutting behavior without altering the real subject's interface or implementation.

## Often used together in the pages
[Timeout](timeout.md), [Architecture Fitness Function](architecture-fitness-function.md), [Consumer-Driven Contract Testing](consumer-driven-contract-testing.md), [Retry](retry.md), [Branch by Abstraction](branch-by-abstraction.md), [Architecture Decision Records](architecture-decision-records.md)
