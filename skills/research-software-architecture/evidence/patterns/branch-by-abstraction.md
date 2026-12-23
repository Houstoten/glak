# Branch by Abstraction

Replace a module inside a running codebase in small releases by putting old and new implementations behind one interface.

Also called: Abstraction Layer Migration

## Seen in these pages
- [Adopt a language, framework or library, or write it yourself](../adopt-a-framework-or-library.md): Lets the old and the new choice exist side by side during a trial or a removal.
- [Add a feature to messy code, or split a huge file, without breaking it](../add-a-feature-to-messy-code.md): Gives old and new code the same interface when a part must be rewritten and not only moved. Not needed for a pure move.
- [Add tests to code that nobody understands before changing it](../add-tests-to-code-nobody-understands.md): Keeps old and new versions callable through the same interface, so one set of tests can check both.
- [Replace a legacy module without a big-bang switch](../replace-a-legacy-module-gradually.md): Put old and new implementations behind one interface, so callers do not know which one runs.
- [Upgrade a major framework version or replace a dead dependency](../upgrade-a-framework-or-replace-a-dependency.md): Puts the old and new library behind one place in your code, or makes the code work with both framework versions, so work can be merged in small steps.

## Problem
A library, data layer or internal module must be replaced, and many parts of the code call it directly. Changing them all at once is risky. A long-lived version control branch drifts from the main line and ends in a hard merge. If some callers move and others are forgotten, two implementations answer the same question differently.

## How it works
Create an interface that describes what callers need from the old module, and implement it with the old code. Move every caller to the interface without changing behaviour, and make the build reject direct use of the old module. Then build the new implementation behind the same interface on the main line, unused at first. One place chooses which one runs, for each slice such as a customer, resource type or operation. When all slices use the new one, delete the old code and the choice. Keep the interface only if it is still useful. Every commit on the way can be released.

## Fits when
- The module has many callers inside one codebase, and replacing it takes longer than one short change
- Other people keep changing the same code during the replacement
- You want to compare old and new, or move one slice at a time

## Leave it out when
- The module has few callers and good tests; replace it in one change
- Calls can be intercepted at the network edge and the old code should not be touched; use strangler-fig
- Outside consumers choose their own upgrade time; use api-versioning
- The old and new modules are meant to behave so differently that no shared interface is honest

## Costs
- The first step changes many files without a visible result
- Details of the old module, such as ordering, errors and transactions, can leak through the interface
- An unfinished replacement leaves two technologies and an extra layer

## Instead of it
- [Strangler Fig](strangler-fig.md): The old part sits behind an address or a route that you can redirect.
- [Feature Toggle](feature-toggle.md): You only need to switch a behaviour on or off.

## Often used together in the pages
[Architecture Fitness Function](architecture-fitness-function.md), [Feature Toggle](feature-toggle.md), [Adapter](adapter.md), [Dependency Injection](dependency-injection.md), [Parallel Run](parallel-run.md), [Reconciliation](reconciliation.md)
