# Component-Based Architecture

Structure user interfaces as compositions of self-contained, reusable components that encapsulate markup, behavior, and styling behind well-defined prop and event interfaces.

Also called: CBA, Component Architecture, Component-Oriented Architecture, UI Component Model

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
