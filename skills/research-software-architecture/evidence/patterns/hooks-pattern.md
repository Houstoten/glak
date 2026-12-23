# Hooks Pattern

Extract and reuse stateful logic in function-based UI components through composable primitives managing state, effects, and lifecycle without class inheritance or wrapper hierarchies.

Also called: Composable Functions, Composition Hooks, Stateful Composables, Custom Hooks

## In a real project: element-hq/element-web
Element, a chat application for the Matrix network, written with React.

- What it does: One hook connects a component to an event source: it adds the listener, removes it when the component goes away, and always calls the newest handler. A second hook builds a state value on top of it.
- Limits: The hook hides timing that is easy to get wrong. One line needs the check for dependencies switched off, because the authors want the effect to run only when the source changes.
- Adding and removing are written once, next to each other. https://github.com/element-hq/element-web/blob/4825122f0b83/apps/web/src/hooks/useEventEmitter.ts#L31-L47
- The value is read again when the component gets another source. https://github.com/element-hq/element-web/blob/4825122f0b83/apps/web/src/hooks/useEventEmitter.ts#L77-L87
- 2021-12-21 (commit): "Space panel should watch spaces for space name changes" This change added the line that reads the value again for a new source. Our reading: before, the old value stayed until the next event. Test a hook with a changed input, not only with the first one. https://github.com/element-hq/element-web/commit/38634f86d190

## Problem
Component frameworks historically relied on class-based inheritance to access lifecycle methods and state management capabilities. Sharing stateful logic across components required structural wrappers such as higher-order components or render props, which produced deeply nested hierarchies that obscured data flow and complicated debugging.

## How it works
Replace class-based lifecycle and state management with composable function primitives invoked from within function components. Each primitive addresses a single concern such as state declaration, side effect synchronization, context access, or performance optimization. These primitives follow strict invocation rules requiring consistent call order at the top level of a component function, enabling the runtime to associate each call with the correct component instance through positional tracking.

## Fits when
- Applications built with function-component frameworks such as React, Vue 3 Composition API, SolidJS, or Preact
- Multiple components sharing identical stateful logic including data fetching, subscriptions, form validation, or animations
- Replacing higher-order component or render prop patterns that create excessive nesting
- Organizing complex components by splitting concerns into focused testable units

## Leave it out when
- Legacy class-component codebases where migration cost exceeds the benefit of hooks adoption
- Simple static sites with minimal interactivity where hooks add unnecessary abstraction
- Stateful logic truly unique to a single component where extraction provides no reuse value
- Teams unfamiliar with closure mechanics and functional composition patterns

## Costs
- Strict invocation rules requiring top-level calls in consistent order create non-obvious constraints enforced by linters
- Dependency array management in effect hooks is error-prone with stale closures causing subtle bugs
- Cascading memoization requirements add complexity that can contradict the initial simplicity promise
- Overuse of effect hooks for non-side-effect logic is a common anti-pattern that degrades performance

## Instead of it
- [Redux (Centralized Store)](redux.md): Take a store when many distant components need the same value. A hook that keeps its own state gives each component a separate copy.
- [Model-View-ViewModel](mvvm.md): Put the state and behaviour of a screen into a view model without user interface code.
- [Decorator](decorator.md): Attach additional responsibilities to an object dynamically by wrapping it in decorator objects sharing the same interface, providing a flexible alternative to subclassing.
- [Template Method](template-method.md): Define the skeleton of an algorithm in a base class method, deferring specific steps to subclasses so they can customize behavior without altering the overall algorithm structure.

## Needs
- [Component-Based Architecture](component-based-architecture.md): A hook runs only inside a function component or another hook.
