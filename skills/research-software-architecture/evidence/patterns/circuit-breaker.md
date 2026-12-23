# Circuit Breaker

Prevent cascading failures in distributed systems by wrapping remote calls in a state-tracking proxy that short-circuits requests to failing dependencies.

Also called: Circuit Breaker Pattern, Fault Tolerance Gate, Stability Pattern

## Seen in these pages
- [Share one database, or let each part own its data](../share-a-database-or-own-the-data.md): Stops waiting for a database that is down, so that its failure stays in one part.
- [Send webhooks to customers' servers reliably and safely](../send-webhooks-reliably.md): Pauses an endpoint that keeps failing, tells its owner, and tests or re-enables it later.
- [Survive a failing dependency](../survive-a-failing-dependency.md): Stops calls after sustained failure, then tests recovery carefully before allowing full traffic. Needed when waiting for timeouts still uses up your capacity. Take the one of your platform or library before you write your own.
- [Keep an outside API from leaking into the code](../wrap-a-third-party-api.md): Stops calling a provider that keeps failing, so its problem does not use up your workers.

## Problem
When services make synchronous calls to remote dependencies, those calls can fail or hang until a timeout expires. If a downstream service becomes slow or unresponsive, callers accumulate blocked threads waiting on timeouts, exhausting critical resources such as memory, thread pools, and database connections.

## How it works
Interpose a circuit breaker proxy between callers and remote operations. The proxy monitors call outcomes and maintains a finite state machine with three states. In the Closed state, requests pass through normally while the breaker tracks failure counts within a rolling time window; when failures exceed a configured threshold the breaker transitions to Open. In the Open state, all requests fail immediately without attempting the remote call, preventing further load on the degraded dependency; a timeout timer begins and upon expiry the breaker transitions to Half-Open.

## Fits when
- Synchronous calls to remote services, databases, or external APIs that can fail or hang
- Systems where a single dependency failure could cascade across multiple upstream services
- Services with finite thread pools or connection pools that could be exhausted by hanging calls
- Microservices architectures with many inter-service dependencies and network boundaries

## Leave it out when
- Protecting in-memory or local operations where the overhead is not justified
- As a substitute for proper exception handling in application business logic
- Message-driven or event-driven architectures with built-in failure isolation such as dead letter queues
- When standard retry with exponential backoff is sufficient and the dependency handles retries well

## Costs
- Adds complexity to the codebase and requires careful operational threshold tuning
- False positives can block requests to healthy services if failure thresholds are too aggressive
- Fallback logic must be explicitly designed and maintained for each protected operation
- Concurrent access to shared circuit breaker state requires thread-safe implementation

## Instead of it
- [Retry](retry.md): The error is short and rare, and the call is safe to repeat.
- [Retry Budget](retry-budget.md): Repeated calls must stay a small share of all calls.

## Needs
- [Timeout](timeout.md): A call that never ends never counts as failed.

## Often used together in the pages
[Retry](retry.md), [Idempotent Operations](idempotent-operations.md), [Outbox Pattern](outbox.md), [Bulkhead](bulkhead.md), [Timeout](timeout.md), [Bounded Context](bounded-context.md)
