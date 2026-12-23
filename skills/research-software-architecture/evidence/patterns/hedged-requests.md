# Hedged Requests

When a repeatable request is slower than usual, send a second copy to another replica, use the first good answer and cancel the other.

Also called: Speculative Retry, Backup Requests, Request Hedging

## In a real project: grafana/tempo
Grafana Tempo, a store for distributed traces that reads its data from object storage.

- What it does: If a read of trace data from object storage takes longer than a set time, a second copy is sent and the first answer is used. Writes are not hedged.
- Limits: It helps when slowness is random. If the whole storage is overloaded, extra copies make it worse, so the start time must be longer than almost all normal requests.
- The wait time and the largest number of copies are settings, and the copies are counted. https://github.com/grafana/tempo/blob/6c2704842459/tempodb/backend/s3/s3.go#L888-L895
- A write with a condition is not sent twice, because the second copy would fail. https://github.com/grafana/tempo/blob/6c2704842459/tempodb/backend/s3/s3.go#L668-L670
- 2021-06-14 (pull request, merged): "p99 from 9.8s -> 2.5s" Measured by the authors in their own system with a wait of 500 ms. They saw almost no extra requests, because 500 ms was above their 99th percentile. https://github.com/grafana/tempo/pull/750

## Problem
Some calls are slow for reasons that have nothing to do with the request: a garbage collection pause, a busy disk, a short queue on one server. A single call rarely meets this, but a page that waits for 100 servers, each slow once in 100 calls, is slow 63 percent of the time.

## How it works
Send the request to one replica. If no answer has come after a delay near the 95th percentile of normal latency, send the same request to a different replica and keep waiting for both. Return the first successful answer, then cancel the other copy. Only the slowest few percent of requests get a second copy, so the extra load stays near 5 percent while the tail becomes much shorter. This works only if three things are true. The operation is safe to run twice at the same time. The replicas are slow independently of each other.

## Fits when
- Read requests to replicated data or stateless services with a strict latency goal
- p99 is many times p50, and slow calls are spread over replicas at random

## Leave it out when
- Writes and other effects, unless the server removes duplicates that arrive at the same time
- Replicas run near capacity, or the slowness comes from overload; fix capacity or use load-shedding
- One particular replica is always slow; use outlier-ejection
- Each call is billed or very expensive, since a cancelled copy may still be charged

## Costs
- Adds load at the replicas and connections in the caller, in normal operation too
- Does nothing when the replicas share the cause, such as one database behind all of them

## Instead of it
- [Retry](retry.md): Transparently re-attempt failed operations caused by transient faults in remote calls, using configurable backoff and jitter to balance recovery probability against downstream load.

## Needs
- [Idempotent Operations](idempotent-operations.md): Ensure an operation produces the same result regardless of how many times it executes, enabling safe retries and duplicate message handling in distributed systems.
