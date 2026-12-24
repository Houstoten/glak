# Optimistic UI Updates

Reflect user actions in the UI before server confirmation, then reconcile with the actual response or roll back on failure, eliminating perceived latency and creating instant responsiveness.

Also called: Optimistic Updates, Optimistic State, Optimistic UI, Optimistic Rendering

## Seen in these pages
- [Choose where frontend state lives, and whether you need a state library](../choose-where-frontend-state-lives.md): Shows a change before the server confirms it, and takes it back if the server refuses.
- [Let several people edit the same document at the same time](../edit-one-document-together.md): Shows the user's own edit at once and keeps it marked as unsent until the server confirms it.
- [Keep an application usable without a connection and send the changes later](../work-offline-and-sync-later.md): Shows a change at once, marked as "not sent yet", and takes it back or marks it if the server refuses.

## Problem
Traditional request-response flows force the interface to wait for a full network round-trip before showing feedback. Users perceive any delay beyond roughly 100 milliseconds as sluggish, and the wait creates uncertainty about whether their action registered.

## How it works
Decouple user-facing feedback from the network round-trip by maintaining two layers of state: an optimistic (temporary) layer shown to the user instantly, and an authoritative layer synced from the server. On user action the system captures the current state as a rollback snapshot, applies the expected outcome to the UI immediately, and fires the asynchronous server request in the background. On success the server response replaces the optimistic state with confirmed data. On failure the UI reverts to the snapshot and surfaces a non-intrusive error notification.

## Fits when
- Social interactions such as likes, follows, comments, and reactions where failure is rare and reversible
- Shopping cart add and remove operations with high success rates
- Messaging and chat where sent messages must appear immediately with delivery status indicators
- Drag-and-drop reordering that reflects the new order instantly while persisting in the background

## Leave it out when
- Financial transactions such as bank transfers, payments, and stock trades where accuracy is non-negotiable
- Operations with irreversible side effects like sending emails or triggering external workflows
- Medical or legal data entry where regulatory requirements demand confirmed accuracy before display
- High-failure-rate environments where unreliable APIs or networks cause frequent disorienting rollbacks

## Costs
- Requires robust rollback logic; omitting it causes persistent UI inconsistency with server state
- Creates a window where displayed state does not match the server truth, confusing users if failure occurs
- Introduces race conditions when multiple concurrent optimistic mutations target the same data
- Not suitable for operations where failure consequences are severe or irreversible

## Instead of it
- [Debounce](debounce.md): Delay execution of a function until a specified quiet period elapses since the last invocation, collapsing bursts of rapid calls into a single effective call.
- [Throttle](throttle.md): Limit execution of a function or request handler to at most once per fixed time window, ensuring predictable cadence and preventing resource exhaustion from high-frequency event streams.
- [Client-Side Prediction and Reconciliation](client-side-prediction.md): Show the player's own actions at once by running the shared rules locally, then correct the guess from each server state by repeating the inputs the server has not seen.

## Often used together in the pages
[Offline-First Architecture](offline-first.md), [Conflict-Free Replicated Data Type](crdt.md), [Soft Delete](soft-delete.md), [Idempotent Operations](idempotent-operations.md), [Component-Based Architecture](component-based-architecture.md), [Redux (Centralized Store)](redux.md)
