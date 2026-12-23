# Timeout

Bound how long a caller waits for an operation, and pass the time left down the call chain, so a slow dependency cannot hold resources without limit.

Also called: Deadline, Deadline Propagation, Request Time Budget

## Problem
A remote call can take far longer than usual or never return. While it waits, the caller holds a thread, a connection, memory and often a lock. A small share of hung calls is enough to use up a pool and fail healthy requests too. Many clients wait forever unless told otherwise: gRPC, for example, sets no deadline by default.

## How it works
Set a limit on every call that crosses a process boundary. At the entry point, turn the time the user or upstream allows into one deadline for the whole request. Before each downstream call, compute the time left, subtract a small reserve for building the reply, and use the smaller of that and a cap chosen for the dependency. If nothing is left, fail without sending. Send the remaining duration with the request so the next service can do the same. When time runs out, cancel the work, not only the wait: close or reset the request and stop child tasks.

## Fits when
- Every network, database, cache, queue and subprocess call, including calls to a process on the same host
- Waits for a lock, a pooled connection or a place in a queue
- Call chains of two or more services, where one deadline should cover the whole request

## Leave it out when
- As a total limit on a healthy long-lived stream; use an idle limit and a maximum lifetime instead
- To bound a job that runs for hours; accept it, return an id and track progress with durable-execution or task-queues
- Around a local step that cannot be interrupted and must finish, such as writing a checkpoint; check the deadline before or after it

## Costs
- A timed-out write has an unknown outcome and needs idempotency or a status check
- A limit set too low turns a small latency increase into errors and extra retry load
- Values drift out of date as latency, payload size and call paths change
- Cancellation must be supported by every layer, or work goes on in the background
