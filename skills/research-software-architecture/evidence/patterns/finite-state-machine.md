# Finite State Machine

Model an entity as occupying one of a finite set of named states with well-defined transitions triggered by events, replacing conditional spaghetti with a declarative behavior description.

Also called: FSM, State Machine, Statechart, Automaton

## Problem
When an entity's behavior depends on its internal state, developers typically reach for boolean flags and nested conditionals. As states multiply, the number of flag combinations grows combinatorially, producing invalid states such as simultaneously loading and errored, duplicated transition logic, and error-prone maintenance.

## How it works
Replace scattered conditionals with an explicit model consisting of a finite set of named states, a set of events that may trigger transitions, transition rules mapping (current-state, event) pairs to target states, optional guard predicates that gate transitions on runtime conditions, and actions that execute on transitions or on state entry and exit. A context object holds a reference to the active state and forwards all inputs to it. Transitions fire by swapping the active state reference, optionally running exit effects on the departing state and entry effects on the arriving state.

## Fits when
- Entity behavior varies by internal state with a well-defined finite set of states
- Multiple boolean flags produce invalid combinations such as isLoading plus isError plus isSuccess
- Checkout flows or order lifecycles where each step has distinct rules and allowed transitions
- UI components with loading, error, success, and idle states including forms modals and wizards

## Leave it out when
- Only two or three states with trivial transitions where a simple if-else suffices
- Behavior is continuous or analog such as physics simulation or gradient-based optimization
- Open-ended decision-making better served by behavior trees planners or rule engines
- State transitions depend on rich historical context requiring pushdown automata or statecharts

## Costs
- Overkill for entities with only two or three states or rarely-changing behavior
- Flat FSMs have no concept of history and cannot remember the previous state without extensions
- Orthogonal behavior dimensions multiply state count combinatorially unless hierarchical or parallel regions are used
- Introduces additional classes or configuration per state increasing file count and indirection
