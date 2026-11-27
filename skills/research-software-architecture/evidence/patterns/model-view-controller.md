# Model-View-Controller

Separate an application into Model, View, and Controller components so that data, presentation, and input handling can evolve and be tested independently.

Also called: MVC, Model View Controller, MV* (family)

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
