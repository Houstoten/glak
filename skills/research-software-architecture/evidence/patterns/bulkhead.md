# Bulkhead

Isolate components into independent resource pools so that failure or exhaustion in one partition cannot cascade into others, preserving system availability through compartmentalization.

Also called: Bulkhead Pattern, Partition Isolation, Cell-Based Architecture, Resource Compartmentalization

## Seen in these pages
- [Use a hosted service, or run ready-made open-source software on your own server](../run-ready-made-software-on-your-own-server.md): Memory, disk and log limits for each application, so that one cannot stop its neighbours.
- [Absorb a flood of messages without losing any or blocking normal work](../absorb-a-flood-of-messages.md): Gives bulk and live work separate queues, workers and limits.
- [Show reports and dashboards without slowing the live application](../reports-without-slowing-the-live-app.md): Gives reports their own small number of connections and workers, so normal requests always have some left.
- [Send webhooks to customers' servers reliably and safely](../send-webhooks-reliably.md): Limits concurrent sends per customer or endpoint, so that one slow endpoint cannot use every worker. Needed when many customers share the same workers. Start with a short timeout and a limit per endpoint.
- [Shed load under pressure](../shed-load-under-pressure.md): Gives each traffic class its own share of capacity, so one class cannot use it all. Needed when different kinds of work share the same workers.
- [Survive a failing dependency](../survive-a-failing-dependency.md): Caps concurrent and waiting calls per dependency, so one slow dependency cannot take all capacity. Needed when one slow dependency can use up workers or connections that other work needs. A separate connection pool with a limit is often enough.

## Problem
In distributed and cloud-native systems, services share underlying resources such as thread pools, connection pools, memory, and CPU. When one service or consumer experiences excessive load, slow responses, or outright failure, it can exhaust those shared resources.

## How it works
Partition system resources into isolated compartments called bulkheads so each component or service group operates within its own dedicated resource allocation. Isolation can be applied at multiple architectural levels: thread pools with separate pools per operation type, connection pools with per-service limits, process or container boundaries with dedicated compute units, database partitions separating read-write or per-tenant workloads, and message queues with dedicated queues per priority level.

## Fits when
- Microservices architectures with many inter-service dependencies sharing resource pools
- Systems where a single dependency failure could cascade across multiple upstream consumers
- Multi-tenant applications requiring tenant-level fault isolation and blast radius reduction
- Services with heterogeneous workloads needing different resource profiles and SLA tiers

## Leave it out when
- Simple monolithic applications with minimal failure risk and few external dependencies
- Systems where the resource overhead of isolation exceeds the reliability benefit gained
- Architectures requiring heavy cross-component shared state that defeats partition isolation
- Resource-constrained environments where dedicated allocations per partition are impractical

## Costs
- Increases architectural and operational complexity with more deployment units to manage
- Less efficient aggregate resource utilization due to dedicated allocations per partition
- Communication between bulkheads may introduce additional network latency
- Maintaining data consistency across isolated compartments adds synchronization challenges

## Instead of it
- [Rate Limiting](rate-limiting.md): One caller must not send too much.

## Needs
- [Bounded Queue](bounded-queue.md): Without a limit on waiting work, the separated part only fails later.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Timeout](timeout.md), [Retry](retry.md), [Autoscaling](autoscaling.md), [Backpressure](backpressure.md), [Bounded Queue](bounded-queue.md)
