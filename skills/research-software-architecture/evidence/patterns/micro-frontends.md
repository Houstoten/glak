# Micro Frontends

Decompose a monolithic frontend into independently developed, tested, and deployed units owned by autonomous teams, composed into a unified user experience at runtime or build time.

Also called: Micro-Frontends, MFE, Frontend Microservices

## In a real project: openshift/console
The web console of OpenShift, a Kubernetes platform. Operators add their own pages to it.

- What it does: Each plugin is built and released on its own, and the console loads it while it runs. The console supplies one copy of shared libraries such as React and the router.
- Limits: Separate release does not mean free choice of versions. A plugin must state which console versions it fits, and must not use a newer version of the design library than the console.
- The goal, and the declared version ranges it needs. https://github.com/openshift/console/blob/6758ab871a82/frontend/packages/console-dynamic-plugin-sdk/README.md#L7-L10
- Sharing the Redux library had also opened the internal state of the console, so it is being taken away. https://github.com/openshift/console/blob/6758ab871a82/frontend/packages/console-dynamic-plugin-sdk/src/shared-modules/console-shared-modules.ts#L84-L91
- 2026-11-03 (pull request, merged): "Currently plugins ship with their own copy of both, they should instead be singleton shared modules." Two parts of React were still duplicated in the plugins. Decide the list of shared libraries early, because each entry is a promise to all plugins. https://github.com/openshift/console/pull/17462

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
