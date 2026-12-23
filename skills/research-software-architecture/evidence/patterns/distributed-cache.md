# Distributed Cache

Store frequently accessed data in memory across multiple networked nodes to reduce read latency, decrease backend load, and scale horizontally beyond single-machine limits.

Also called: Distributed Caching Layer, Shared Cache Cluster, Remote Cache, Multi-Node Cache

## Seen in these pages
- [Cache expensive reads without leaving stale data behind after a write](../cache-with-safe-invalidation.md): Hold one shared copy, so that a purge reaches all servers at once.
- [Rate-limit a public API](../rate-limit-a-public-api.md): Holds the counters in one fast store that every instance shares, with expiry so idle keys disappear. Size it so that live counters are not evicted. Needed when several instances must share one limit.

## Problem
Applications at scale face a fundamental bottleneck when every read request hits the primary data store. Database queries that take 20-50ms individually become devastating when multiplied across millions of concurrent requests, consuming connection pools, CPU, and I/O bandwidth on the database server.

## How it works
Deploy a cluster of cache servers that hold key-value pairs in memory, partitioned across nodes using consistent hashing. The hash ring maps each key to a position on a circular address space; walking clockwise from that position finds the responsible node. Virtual nodes ensure even key distribution across physical servers with varying capacity. Replication, typically two to three copies per key, provides fault tolerance so that if one node fails, reads are served transparently from replicas.

## Fits when
- Read-heavy workloads where the same data is accessed repeatedly with a read-to-write ratio exceeding ten to one
- Systems handling ten thousand or more requests per second where the database alone cannot sustain the load
- Multi-instance applications requiring shared cache state across all application replicas
- Geographically distributed systems needing low-latency access from multiple regions

## Leave it out when
- Write-heavy workloads where cache hit ratios would be too low to justify the overhead
- Applications requiring strong transactional consistency guarantees such as financial ledgers or inventory counts
- Small-scale applications where a single-node in-process cache provides sufficient performance
- Datasets smaller than the available RAM on a single server making distribution unnecessary

## Costs
- Introduces cache invalidation complexity which requires careful strategy selection and operational discipline
- Creates eventual consistency windows where stale data may be served until TTL expiry or explicit invalidation
- Hot keys concentrate load on specific nodes creating bottlenecks even in a distributed system
- Requires operational overhead for monitoring, capacity planning, failure detection, and rebalancing

## Instead of it
- [Memoization](memoization.md): Cache the return values of pure functions keyed by their input arguments so repeated calls with identical inputs return instantly without recomputation.

## Special form of
- [Caching](caching.md): It is shared by several servers.

## Often used together in the pages
[Cache-Aside](cache-aside.md), [Read Replica](read-replica.md), [Outbox Pattern](outbox.md), [Publish-Subscribe](publish-subscribe.md), [Cache Invalidation](cache-invalidation.md), [Cache Stampede Prevention](cache-stampede-prevention.md)
