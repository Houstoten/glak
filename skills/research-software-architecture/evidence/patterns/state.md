# State

Allow an object to alter its behavior when its internal state changes by delegating state-specific work to discrete state objects behind a common interface.

Also called: Objects for States, State Object

## In a real project: apache/flink
Apache Flink, a system that processes streams of data.

- What it does: The adaptive scheduler has one class per phase of a job, such as waiting for resources, executing or restarting. It passes each call to the current state object, and only if that state supports the call.
- Limits: The number of classes and interfaces is large. For three states with little behaviour, an enum and a table of allowed changes is shorter.
- A late message reaches the state object only if the state has a running job. Otherwise the answer is false. https://github.com/apache/flink/blob/5d8d644064b6/flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/adaptive/AdaptiveScheduler.java#L861-L867
- One method changes the state. It refuses a change that starts inside another change. https://github.com/apache/flink/blob/5d8d644064b6/flink-runtime/src/main/java/org/apache/flink/runtime/scheduler/adaptive/AdaptiveScheduler.java#L1689-L1712
- 2021-02-22 (pull request, closed without a merge on GitHub): "Increase robustness by moving the onEnter into the constructor of the states." A state object now does its entry work when it is created, so it cannot exist without it. GitHub shows the request as closed, but commit 85879bf with this change names it. https://github.com/apache/flink/pull/14963

## Problem
When an object must exhibit different behaviors depending on its internal state, naive implementations embed all variants inside the class using conditional statements that check the current state in every method. As the number of states grows these conditionals multiply across methods, creating fragile, duplicated, and hard-to-maintain code.

## How it works
Extract each state's behavior into its own class implementing a common state interface. The original class (the context) holds a reference to the current state object and delegates all state-dependent operations through that interface. State transitions replace the active state object with another instance, allowing behavior to change dynamically at runtime. Concrete state classes may hold a back-reference to the context in order to trigger transitions or query shared data.

## Fits when
- An object's behavior varies significantly across a large number of internal states
- Methods contain large conditional blocks that branch on the object's current state
- State transitions are dynamic and must happen at runtime
- Multiple operations share the same state-conditional structure

## Leave it out when
- The object has only two or three states that rarely change
- State logic is simple enough that a single enum and switch statement are sufficient
- State-dependent behavior differences are trivial and do not justify class-per-state overhead
- The state machine is static and fully known at compile time with no need for extensibility

## Costs
- Increases total class count with one class per state
- May be overkill for state machines with few states or infrequent changes
- Transition chains can become hard to trace when concrete states reference each other directly
- Context and state interface must agree on method signatures making interface changes costly

## Instead of it
- [Strategy](strategy.md): Take it when the caller chooses the behaviour once and the object does not move from one to the next.
- [Finite State Machine](finite-state-machine.md): Take a table of states and allowed changes when the rules about changes matter more than behaviour per state.
- [Template Method](template-method.md): Define the skeleton of an algorithm in a base class method, deferring specific steps to subclasses so they can customize behavior without altering the overall algorithm structure.
- [Redux (Centralized Store)](redux.md): Centralize application state into a single immutable store mutated exclusively through dispatched actions processed by pure reducers, producing predictable and reproducible state transitions.

## Special form of
- [Strategy](strategy.md): Define a family of interchangeable algorithms, encapsulate each behind a common interface, and allow runtime selection so the algorithm varies independently of the clients that use it.
