# Micro Frontends

Decompose a monolithic frontend into independently developed, tested, and deployed units owned by autonomous teams, composed into a unified user experience at runtime or build time.

Also called: Micro-Frontends, MFE, Frontend Microservices

## Problem
As web applications grow in scope and complexity, the frontend layer becomes a monolithic bottleneck that impedes development velocity. Multiple teams contribute to a single shared codebase, producing merge conflicts, long build times, coordinated release cycles, and fragile coupling between unrelated features.

## How it works
Decompose the frontend application into multiple smaller applications, each responsible for a distinct business domain or feature area. A container (shell) application handles routing and orchestration while individual micro frontends render their portion of the UI. Each micro frontend is a self-contained unit encompassing its own UI components, state management, data fetching, and optionally a Backend-for-Frontend service. Teams own vertical slices from database through UI rather than horizontal technical layers.

## Fits when
- Multiple autonomous teams (3+) working on the same user-facing product needing independent deployment
- Large, long-lived applications with distinct domain boundaries such as checkout, catalog, and profile
- Legacy monolith modernization requiring incremental migration without a full rewrite
- Organizations where independent feature delivery provides clear business value and DevOps maturity exists

## Leave it out when
- Small teams (1-2) or early-stage products where a monolith is simpler and faster
- Applications requiring extremely tight synchronized UX such as real-time collaboration or high-fidelity animation
- Performance-critical bandwidth-constrained environments where JavaScript payload size is paramount
- Projects without clear domain boundaries where features are tightly coupled

## Costs
- Payload duplication as independent bundles ship redundant copies of shared libraries
- Increased operational complexity across repositories, build pipelines, CDN configurations, and monitoring
- UX inconsistency without strong governance and a shared design system
- Integration testing difficulty spanning multiple independently deployed applications

## Instead of it
- [Modular Monolith](modular-monolith.md): Take one frontend, divided into modules with clear borders, when all teams can release together.
- [Layered Architecture](layered-architecture.md): Organize application components into horizontal layers with strict downward dependencies, isolating presentation, business logic, and data access concerns.
- [React Server Components](react-server-components.md): Render React components on the server and stream serialized output to the client without shipping component code, reducing bundles while composing freely with interactive client components.
- [Model-View-Controller](model-view-controller.md): Separate an application into Model, View, and Controller components so that data, presentation, and input handling can evolve and be tested independently.

## Special form of
- [Microservices](microservices.md): Structure an application as a collection of small, autonomous services organized around business capabilities, each independently deployable, scalable, and owned by a cross-functional team.
