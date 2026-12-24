# Finite State Machine

Model an entity as occupying one of a finite set of named states with well-defined transitions triggered by events, replacing conditional spaghetti with a declarative behavior description.

Also called: FSM, State Machine, Statechart, Automaton

## Seen in these pages
- [Choose how to organise the code of a game](../structure-a-game.md): Keeps the allowed states of a character or of the whole game clear, such as menu, playing and paused.
- [Animate a web page without slowing it down](../animate-a-web-page-without-slowing-it.md): Keeps one state, such as still, running or paused, so that a pause by the visitor is not undone when the element scrolls back into view.
- [Let other people extend your product without breaking it](../extend-a-product-with-plugins.md): Tracks starting, running, failed and stopped for each plugin. Calls are routed only to running plugins. A simple on and off setting is enough for plugins inside the main program.
- [Import a large file from a user in the background and report the bad rows](../import-a-large-file-from-a-user.md): Names the states of the import, such as waiting for confirmation, running, finished, finished with errors and failed, and the state of each row.
- [Know when an item that passes through several services is finished](../know-when-an-item-is-finished-across-services.md): Lists the states, says which are final, and allows only valid changes.
- [Take a payment or order and reliably tell other services](../pay-and-notify.md): Names every payment status, including "unknown", and allows only valid transitions, so a timeout is not treated as a failure.
- [Stop two users from booking the same thing or overwriting each other's changes](../prevent-double-booking-and-lost-edits.md): Lists the allowed changes between held, booked, paid, expired and cancelled, so a late message cannot revive an old booking without a check.
- [Accept webhooks from another company without losing, faking or repeating them](../receive-webhooks-safely.md): Rejects changes that would move an object backwards when events arrive out of order.
- [Replace a pile of conditions or business rules](../replace-a-pile-of-conditions.md): Lists the allowed states and the changes between them. Fits when the question is what may happen next.
- [Talk with a voice assistant in real time](../talk-with-a-voice-assistant-in-real-time.md): Keeps one clear state, such as listening, thinking, speaking or interrupted, and decides which events may change it.
- [Let users upload large files straight to object storage](../upload-large-files-directly-to-storage.md): Saves the upload as pending before the URL is issued, and moves it to ready once, after the checks.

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

## Instead of it
- [Chain of Responsibility](chain-of-responsibility.md): Decouple request senders from receivers by passing requests along a chain of handlers, where each handler either processes the request or forwards it to the next.
- [Redux (Centralized Store)](redux.md): Centralize application state into a single immutable store mutated exclusively through dispatched actions processed by pure reducers, producing predictable and reproducible state transitions.
- [State](state.md): Allow an object to alter its behavior when its internal state changes by delegating state-specific work to discrete state objects behind a common interface.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Timeout](timeout.md), [Dead Letter Queue](dead-letter-queue.md), [Reconciliation](reconciliation.md), [Retry](retry.md), [Task Queues](task-queues.md)
