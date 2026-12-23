# Redux (Centralized Store)

Centralize application state into a single immutable store mutated exclusively through dispatched actions processed by pure reducers, producing predictable and reproducible state transitions.

Also called: Redux Pattern, Centralized State Management, Single Store Architecture, Predictable State Container

## Seen in these pages
- [Choose where frontend state lives, and whether you need a state library](../choose-where-frontend-state-lives.md): One global store that is changed only through named actions.

## Problem
As client-side applications grow in complexity, state becomes scattered across dozens of components each managing their own slice of data. When multiple components depend on and modify the same state, synchronization breaks down.

## How it works
Extract all shared state from individual components into a single centralized store object that serves as the sole source of truth. All state mutations flow through a strict unidirectional cycle. Components dispatch Action objects, which are plain serializable descriptors carrying a type identifier and an optional payload. The store passes the current state and the dispatched action to a pure Reducer function, which returns a new state object without mutating the previous one.

## Fits when
- Large applications where many components across the tree read and write the same shared state
- Teams requiring strict predictable patterns that scale across multiple developers modifying state concurrently
- Applications needing time-travel debugging, action logging, or state replay for QA and diagnostics
- Server-rendered applications that serialize store state on the server and hydrate it on the client

## Leave it out when
- Small applications where state is local to a handful of components and prop passing is sufficient
- Prototypes or MVPs where development speed matters more than architectural predictability
- Applications where most state is server-owned and managed through data fetching libraries
- Bundle-size-critical contexts where a three-kilobyte alternative delivers equivalent functionality

## Costs
- Boilerplate for actions, reducers, and selectors exceeds lighter alternatives even with toolkit abstractions
- Every state change triggers subscriber notification requiring memoized selectors to avoid unnecessary re-renders
- Single store can become a monolithic state tree that is difficult to reason about without disciplined slice organization
- Asynchronous flows require middleware such as thunks or sagas adding conceptual layers beyond the core pattern

## Instead of it
- [Model-View-ViewModel](mvvm.md): Put the state and behaviour of a screen into a view model without user interface code.
- [Finite State Machine](finite-state-machine.md): Model an entity as occupying one of a finite set of named states with well-defined transitions triggered by events, replacing conditional spaghetti with a declarative behavior description.
- [State](state.md): Allow an object to alter its behavior when its internal state changes by delegating state-specific work to discrete state objects behind a common interface.
- [Hooks Pattern](hooks-pattern.md): Extract and reuse stateful logic in function-based UI components through composable primitives managing state, effects, and lifecycle without class inheritance or wrapper hierarchies.

## Special form of
- [Unidirectional Data Flow](unidirectional-data-flow.md): Enforce a single-direction cycle for all state mutations through actions, dispatch, store update, and view re-render so data flows predictably and cascading update chains are structurally impossible.

## Often used together in the pages
[Optimistic UI Updates](optimistic-ui-updates.md), [Component-Based Architecture](component-based-architecture.md), [Unidirectional Data Flow](unidirectional-data-flow.md), [Cache Invalidation](cache-invalidation.md), [Stale-While-Revalidate](stale-while-revalidate.md)
