# Model-View-Controller

Separate an application into Model, View, and Controller components so that data, presentation, and input handling can evolve and be tested independently.

Also called: MVC, Model View Controller, MV* (family)

## Seen in these pages
- [Put business logic in controllers, services, models or the database](../where-business-logic-lives.md): Separates web input and output from the rules.

## Problem
As applications grow beyond trivial complexity, mixing data management, presentation logic, and user input handling in the same code units produces a tangled system that is difficult to maintain, test, extend, or develop in parallel.

## How it works
Divide the application into three distinct, loosely-coupled components with well-defined responsibilities. The Model manages application data and business rules, remaining completely ignorant of the UI. When its state changes it notifies interested parties through an observer mechanism. The View renders the Model's data for user consumption, observing the Model for state changes and updating its display accordingly, but never modifying the Model directly. Multiple Views can present the same Model simultaneously in different formats.

## Fits when
- Medium to large applications where maintainability and team scalability outweigh setup cost
- Applications requiring multiple simultaneous presentations of the same data
- Team projects where frontend and backend developers work in parallel
- Web applications with structured server-side rendering such as Rails, Django, ASP.NET MVC, or Laravel

## Leave it out when
- Simple static websites with no dynamic data
- Rapid prototypes where speed of delivery trumps architectural purity
- Very small applications where the three-layer overhead exceeds the benefit
- Real-time interactive UIs with heavy client-side state better served by MVVM or reactive component architectures

## Costs
- Three-layer architecture, observer wiring, and routing configuration add disproportionate setup cost for simple CRUD apps or prototypes
- Views reacting to Model notifications create event chains that are difficult to trace and debug compared to sequential procedural code
- UI-specific state such as selection highlighting, form validation messages, and sort order does not naturally belong in Model, View, or Controller
- Each feature requires touching three files or classes minimum, generating repetitive boilerplate

## Instead of it
- [Hexagonal Architecture](hexagonal-architecture.md): Isolate core logic from infrastructure by defining technology-agnostic ports and pluggable adapters, enabling the system to be driven equally by users, tests, APIs, or batch scripts.
- [Micro Frontends](micro-frontends.md): Decompose a monolithic frontend into independently developed, tested, and deployed units owned by autonomous teams, composed into a unified user experience at runtime or build time.
- [Modular Monolith](modular-monolith.md): Organize a single-deployment-unit application into loosely coupled, domain-oriented modules with enforced boundaries and stable facade APIs.
- [Unidirectional Data Flow](unidirectional-data-flow.md): Enforce a single-direction cycle for all state mutations through actions, dispatch, store update, and view re-render so data flows predictably and cascading update chains are structurally impossible.
- [Jamstack](jamstack.md): Decouple frontend delivery from backend logic by pre-rendering markup at build time and serving it from a CDN, with dynamic functionality provided through JavaScript and APIs.
- [Model-View-ViewModel](mvvm.md): Put the state and behaviour of a screen into a view model without user interface code.

## Special form of
- [Layered Architecture](layered-architecture.md): Organize application components into horizontal layers with strict downward dependencies, isolating presentation, business logic, and data access concerns.

## Often used together in the pages
[Active Record](active-record.md), [Aggregate Root](aggregate-root.md), [Domain Model](domain-model.md), [Service Layer](service-layer.md), [Transaction Script](transaction-script.md), [Task Queues](task-queues.md)
