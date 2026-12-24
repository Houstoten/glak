# Component-Based Architecture

Structure user interfaces as compositions of self-contained, reusable components that encapsulate markup, behavior, and styling behind well-defined prop and event interfaces.

Also called: CBA, Component Architecture, Component-Oriented Architecture, UI Component Model

## Seen in these pages
- [Choose where frontend state lives, and whether you need a state library](../choose-where-frontend-state-lives.md): The first choice on that page keeps state in the component that uses it and passes it down to its children.
- [Choose how to organise the code of a game](../structure-a-game.md): Builds a game object from small parts, such as health, movement and weapon, instead of a deep tree of classes. The catalogue entry describes user interfaces; the idea of small parts is the same.
- [Split a huge file, class or function](../split-a-huge-file-or-function.md): For screens, gives each visible part its own file, state and inputs.

## In a real project: WordPress/gutenberg
Gutenberg, the block editor of WordPress. Its component package is also used by plugins from other authors.

- What it does: Buttons, menus and other parts are shared components with a public set of properties. The team may rewrite the inside of a component, but keeps the outside or makes a second version.
- Limits: This care is needed because strangers use the components. In one application you can change a component and all its users in one commit.
- What counts as public, and two ways to rewrite a component: keep the same outside, or add a new one. https://github.com/WordPress/gutenberg/blob/2b3e0d8b1234/packages/components/CONTRIBUTING.md#L739-L762
- An old property name still works. Even the identity of an object that is passed back turned out to matter to users. https://github.com/WordPress/gutenberg/blob/2b3e0d8b1234/packages/components/src/custom-select-control/index.tsx#L22-L33
- 2024-02-13 (pull request, merged): "standardize the procedure of introducing a new version of an existing component" Written after the team had made new versions of several components, such as the tooltip and the dropdown menu. https://github.com/WordPress/gutenberg/pull/58789

## Problem
Monolithic frontend codebases create tightly coupled interfaces where changes in one area cascade unpredictably through the entire application.

## How it works
Decompose the user interface into a tree of encapsulated components, each responsible for a single concern. Components communicate through explicit contracts: props flow data downward from parent to child, events and callbacks signal upward from child to parent, and slots or children enable content projection for flexible composition. Each component manages its own rendering logic and optionally its own local state, while global application state is externalized into dedicated state management layers.

## Fits when
- Applications with repeating UI patterns across multiple screens or products
- Teams larger than three to four developers working on the same frontend codebase
- Projects requiring a shared design system or component library
- Single-page applications and progressive web apps with complex interactive UIs

## Leave it out when
- Very small projects such as landing pages or simple forms where the overhead exceeds the benefit
- Static content sites with minimal interactivity where server-rendered HTML suffices
- Applications with strict real-time rendering requirements where component abstraction overhead is unacceptable
- Prototypes and throwaway experiments where reusability provides no value

## Costs
- Overly fine-grained decomposition creates management overhead; overly coarse components reduce reusability
- As the component tree grows, managing data flow through prop drilling, event bubbling, and context becomes complex
- Deeply nested component trees can cause rendering cascades, unnecessary re-renders, and increased memory usage
- Choosing among state management approaches introduces architectural decisions with long-term consequences

## Instead of it
- [Model-View-Controller](model-view-controller.md): Take pages made from server templates when they have little behaviour in the browser.
- [Entity Component System](entity-component-system.md): Describe each object as an id with separate pieces of data, and put behaviour in systems that run over all objects that have the needed data.
- [Layered Architecture](layered-architecture.md): Organize application components into horizontal layers with strict downward dependencies, isolating presentation, business logic, and data access concerns.

## Often used together in the pages
[Command](command.md), [Optimistic UI Updates](optimistic-ui-updates.md), [Redux (Centralized Store)](redux.md), [Unidirectional Data Flow](unidirectional-data-flow.md), [Cache Invalidation](cache-invalidation.md), [Stale-While-Revalidate](stale-while-revalidate.md)
