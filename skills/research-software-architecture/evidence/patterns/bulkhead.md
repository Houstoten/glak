# Bulkhead

Isolate components into independent resource pools so that failure or exhaustion in one partition cannot cascade into others, preserving system availability through compartmentalization.

Also called: Bulkhead Pattern, Partition Isolation, Cell-Based Architecture, Resource Compartmentalization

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
