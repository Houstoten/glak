# Task Queues

Decouple work submission from execution by buffering tasks in a persistent queue and dispatching them to a scalable pool of competing workers that process items asynchronously off the request path.

Also called: Job Queue, Work Queue, Background Job Queue, Distributed Task Queue, Async Worker Queue

## Problem
Applications routinely encounter operations that are too slow or resource-intensive to execute within a synchronous request-response cycle. Report generation, media transcoding, webhook delivery, payment reconciliation, and third-party API calls can each take seconds to minutes.

## How it works
Introduce a durable queue between the components that produce work (producers) and the components that execute it (workers). Producers serialize task descriptors — containing the operation type, parameters, and correlation metadata — and enqueue them without waiting for completion. Workers poll or subscribe to the queue, claim individual tasks via visibility locks or acknowledgment protocols, execute the operation, and signal success or failure.

## Fits when
- Application performs long-running operations that should not block user-facing requests
- Traffic patterns are bursty and downstream services cannot absorb peak load synchronously
- Multiple independent tasks can execute in parallel without mutual coordination
- Failed operations must be retried automatically with configurable back-off policies

## Leave it out when
- Application requires synchronous low-latency responses within the same HTTP cycle
- Tasks have strict ordering dependencies that prevent any parallel execution
- Workload is consistently low enough that direct in-process function calls suffice
- Adding queue infrastructure would be unjustified over-engineering for a simple system

## Costs
- Adds operational complexity requiring queue infrastructure provisioning, monitoring, and capacity management
- Introduces latency between task submission and completion making it unsuitable for real-time responses
- One-way communication requires a separate callback or polling mechanism to return results to producers
- Message ordering is not guaranteed when multiple workers compete requiring idempotent task handlers
