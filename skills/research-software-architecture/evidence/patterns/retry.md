# Retry

Transparently re-attempt failed operations caused by transient faults in remote calls, using configurable backoff and jitter to balance recovery probability against downstream load.

Also called: Retry Pattern, Automatic Retry, Retry with Backoff, Transient Fault Handling

## Problem
Distributed systems depend on remote services, databases, and third-party APIs that are subject to transient failures: momentary network drops, service throttling (HTTP 429), temporary unavailability, and timeouts caused by load spikes. These faults are typically self-correcting within seconds to minutes.

## How it works
Wrap outbound calls in a retry executor that intercepts failures and re-attempts the operation according to a configurable policy. The policy specifies which errors are retryable (transient versus permanent), the maximum number of attempts, the delay strategy between attempts (none, fixed, linear, exponential, or exponential with jitter), a backoff cap to bound maximum wait time, and optional jitter to decorrelate concurrent retriers. On each failure the executor evaluates whether the error is retryable and whether attempts remain; if so it waits the computed delay then retries.

## Fits when
- Synchronous calls to remote services, databases, or third-party APIs with known transient failure modes
- Operations that fail with retryable status codes such as 429, 503, 504, or connection reset errors
- Idempotent operations like GET, PUT, or DELETE with idempotency keys that are safe to repeat
- Batch or background processing where additional latency from retries is acceptable

## Leave it out when
- Non-idempotent operations without idempotency keys where retries risk duplicate mutations
- Long-lasting or permanent faults where retrying wastes resources and a circuit breaker is more appropriate
- Failures caused by invalid client requests such as 400, 401, 403, or 404 status codes
- As a substitute for capacity planning, auto-scaling, or architectural improvements

## Costs
- Adds latency to operations that fail then succeed due to cumulative backoff delay
- Non-idempotent operations risk duplicate side effects such as double charges or duplicate writes
- Uncontrolled retries without backoff or caps can cause retry storms that deepen outages
- Layered retries across application, SDK, and proxy multiply attempts geometrically
