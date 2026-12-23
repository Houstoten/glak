# Unidirectional Data Flow

Enforce a single-direction cycle for all state mutations through actions, dispatch, store update, and view re-render so data flows predictably and cascading update chains are structurally impossible.

Also called: Flux Architecture, One-Way Data Flow, Redux Pattern, Flux/Redux, Single-Direction State Management

## Seen in these pages
- [Choose where frontend state lives, and whether you need a state library](../choose-where-frontend-state-lives.md): Data goes down to components and changes go up as events, so each value has one owner.
- [Structure a mobile app: modules, state, offline data and shared code](../structure-a-mobile-app.md): Lets state change in one place only, in answer to actions.

## Problem
Client-side applications using bidirectional data binding allow models and views to update each other freely. When one model changes it can trigger a cascade of updates across other models and views, making it extremely difficult to trace the root cause of a specific state change.

## How it works
Constrain all state mutations to a strict unidirectional cycle. Views dispatch Actions, which are plain serializable objects carrying a type identifier and an optional payload describing the intended mutation. A central Store receives each action and applies a pure reducer function that computes the next state from the previous state and the action without side effects. The store then notifies all subscribed views of the new state, and views re-render based on the updated data. Views never mutate state directly; they can only express intent through actions.

## Fits when
- Applications with shared state accessed by many components at different depths in the component tree
- Complex user workflows where state changes have non-local effects such as e-commerce carts affecting headers, sidebars, and checkout simultaneously
- Applications requiring undo-redo, action replay, or mutation audit logging
- Team environments where explicit mutation paths reduce merge conflicts and improve code review clarity

## Leave it out when
- Simple applications with minimal shared state where React useState and useContext provide sufficient management
- Prototypes and MVPs where development speed matters more than architectural rigor
- Applications where most state is local to individual components such as animation controllers and form field transients
- Server-rendered pages with minimal client-side interactivity where the overhead of a store provides no benefit

## Costs
- Significant boilerplate overhead in classical implementations requiring separate action types, action creators, reducers, and selectors for each state domain
- Indirection increases cognitive load since even simple mutations require dispatching an action and defining a reducer case
- Overkill for local component state such as form field values, toggle visibility, and animation transients that do not need global coordination
- Global store can become a monolithic state blob without disciplined domain segmentation and slice boundaries

## Instead of it
- [Model-View-Controller](model-view-controller.md): Separate an application into Model, View, and Controller components so that data, presentation, and input handling can evolve and be tested independently.

## Often used together in the pages
[Optimistic UI Updates](optimistic-ui-updates.md), [Component-Based Architecture](component-based-architecture.md), [Redux (Centralized Store)](redux.md), [Cache Invalidation](cache-invalidation.md), [Stale-While-Revalidate](stale-while-revalidate.md), [Feature-First Organization](feature-first-organization.md)
