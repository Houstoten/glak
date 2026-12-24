# Actor Model

Structure concurrent systems as isolated lightweight actors that communicate exclusively through asynchronous message passing, eliminating shared mutable state.

Also called: Actor Pattern, Actor-Based Concurrency, Message-Passing Concurrency Model

## In a real project: livebook-dev/livebook
Livebook, a web app for interactive notebooks, written in Elixir.

- What it does: Each open notebook is one process that owns its state. Browsers send it messages, it handles them one at a time and tells all clients about each change.
- Limits: Erlang and Elixir have such processes built in. In other languages you need a library and must build supervision yourself. The state is in memory, so saving it is a separate task.
- The comment states the design. One process holds the truth and clients send it requests. https://github.com/livebook-dev/livebook/blob/551d97d6c975/lib/livebook/session.ex#L2-L9
- A message from a client becomes an operation on the state of this one process. https://github.com/livebook-dev/livebook/blob/551d97d6c975/lib/livebook/session.ex#L1232-L1237
- 2021-01-11 (pull request, merged): "I designed the process, so that it doesn't know about the session/notebook." Running user code got its own process, separate from the notebook. We read this as keeping each process to one task, linked only by messages. https://github.com/livebook-dev/livebook/pull/5

## Problem
Traditional concurrent programming relies on threads sharing mutable memory protected by locks.

## How it works
Decompose a system into independent lightweight entities called actors. Each actor encapsulates its own private state and a mailbox (message queue). Communication happens exclusively through asynchronous message passing rather than direct method calls. Each actor processes messages sequentially, one at a time, from its mailbox. This single-threaded-per-actor guarantee eliminates the need for locks because internal state mutations are always safe with no concurrent access.

## Fits when
- Systems requiring high concurrency with thousands or more independent stateful entities such as chat sessions, game entities, or IoT device twins
- Distributed systems where components must fail independently and recover automatically
- Event-driven architectures where asynchronous message processing is the natural communication model
- Multi-core systems where thread-based concurrency has become unmanageable

## Leave it out when
- Simple synchronous request-response applications where blocking calls are acceptable
- Systems requiring frequent cross-entity queries or aggregations optimized for bulk operations
- Problems where unavoidable blocking I/O would freeze actor processing pipelines
- Applications where debugging simplicity is paramount and the team lacks actor model experience

## Costs
- Asynchronous distributed message flows are significantly harder to trace and debug than synchronous call stacks
- Operations communicate results via reply messages rather than return values, requiring more elaborate coordination
- Under extreme throughput demands the mailbox queues can become bottlenecks and interfere with CPU cache efficiency
- Developers accustomed to object-oriented or imperative styles must adopt a fundamentally different mental model

## Instead of it
- [Keyed Work Queue](keyed-work-queue.md): Take a queue that handles one key at a time when the state is in a database and you only need order for each key.
- [Optimistic Concurrency Control](optimistic-concurrency-control.md): Take a version check in the database when edits rarely meet and no state has to stay in memory.
- [Event Loop](event-loop.md): Continuously monitor an event queue and dispatch each incoming event to its registered handler on a single thread, enabling high-concurrency non-blocking I/O without thread-per-connection overhead.
- [WebSocket](websocket.md): Establish a persistent full-duplex channel over a single TCP connection, enabling bidirectional real-time data exchange between client and server without repeated HTTP overhead.
- [Lock-Free Ring Buffer](lock-free-ring-buffer.md): Pass data from exactly one thread to exactly one other through a fixed block of memory, so that neither side ever waits for a lock.
