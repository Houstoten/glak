# Event Loop

Continuously monitor an event queue and dispatch each incoming event to its registered handler on a single thread, enabling high-concurrency non-blocking I/O without thread-per-connection overhead.

Also called: Reactor Loop, Message Loop, Run Loop, Event Dispatcher Loop

## Problem
Traditional thread-per-connection architectures allocate a dedicated OS thread for each concurrent client.

## How it works
Centralize all I/O dispatch into a single-threaded loop that blocks on a system-level event demultiplexer (epoll on Linux, kqueue on macOS/BSD, IOCP on Windows) waiting for any registered handle to signal readiness. When one or more handles become ready, the loop invokes the corresponding callback handlers synchronously, one at a time, then returns to waiting. Because each handler runs to completion before the next event is dispatched, there is no concurrent access to shared state and no need for locks.

## Fits when
- High-concurrency network servers handling thousands of simultaneous connections (HTTP, WebSocket, proxy)
- I/O-bound workloads where most time is spent waiting for network, disk, or database responses
- Real-time systems requiring low-latency event dispatch such as GUI frameworks and game loops
- Microservice architectures where each service handles many lightweight short-lived requests

## Leave it out when
- CPU-intensive workloads (image processing, ML inference, cryptographic computation) where a single long computation blocks the loop
- Systems requiring true parallelism across multiple cores for compute-bound tasks
- Simple synchronous request-response flows with low concurrency where async dispatch adds unnecessary complexity
- Hard real-time systems where any handler latency is unacceptable

## Costs
- CPU-bound work in any handler blocks all other events from being dispatched causing latency spikes
- Deeply nested asynchronous callbacks produce hard-to-read code (callback hell) partially mitigated by async/await
- Non-linear execution flow makes stack traces incomplete and stepping through a debugger unintuitive
- Uncaught exceptions in a handler can crash the entire loop since there is no parent thread to absorb the failure

## Instead of it
- [Process Isolation](process-isolation.md): Take separate processes for heavy computation or code you do not trust. In a loop, both stop everyone else.
- [Serverless](serverless.md): Delegate infrastructure management to cloud providers, running business logic in ephemeral event-triggered functions and managed services to eliminate server provisioning.
- [Actor Model](actor-model.md): Structure concurrent systems as isolated lightweight actors that communicate exclusively through asynchronous message passing, eliminating shared mutable state.
- [Task Queues](task-queues.md): Decouple work submission from execution by buffering tasks in a persistent queue and dispatching them to a scalable pool of competing workers that process items asynchronously off the request path.

## Often used together in the pages
[Finite State Machine](finite-state-machine.md), [Fixed Time Step](fixed-time-step.md), [Observer](observer.md), [End-to-End Testing](end-to-end-testing.md), [Metrics Collection](metrics-collection.md), [Seeded Randomness](seeded-randomness.md)
