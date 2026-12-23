# Consistent Hashing

Map keys to a changing set of nodes so that every client computes the same owner, and adding or removing a node moves only about that node's share of the keys.

Also called: Hash Ring, Ketama Hashing, Rendezvous Hashing

## In a real project: thanos-io/thanos
Thanos, which adds long-term storage and a shared view to Prometheus. The code is the part that receives metrics.

- What it does: Each receiver has many points on a hash ring. A time series goes to the first point after its hash, and the next different receivers, spread over zones, hold the copies.
- Limits: It only decides who owns a series. When a receiver joins or leaves, the series that move need a plan of their own, and all receivers must use the same list.
- Every receiver is placed on the ring many times, which evens out the shares. https://github.com/thanos-io/thanos/blob/36aaab61c162/pkg/receive/hashring.go#L160-L175
- The owner is the first point at or after the hash of the series. After the last point it starts again at the first. https://github.com/thanos-io/thanos/blob/36aaab61c162/pkg/receive/hashring.go#L236-L249
- 2019-06-05 (pull request, merged): "The hashring does not implement consistent hashing because today we do not care about needing to shift data around between scale-up/scale-down." The simple start was a choice. All data was to be flushed whenever the number of receivers changed. https://github.com/thanos-io/thanos/pull/1217
- 2021-12-18 (issue): "Every time new replica is added or removed series shards are jumping across replicas." The simple modulo rule became a problem once receivers were added and removed often. This issue led to the ring. https://github.com/thanos-io/thanos/issues/4972

## Problem
Several caches, shards or stateful servers divide a set of keys, and each caller must find the owner of a key without asking a central directory. The obvious rule, hash(key) mod N, breaks when N changes: going from 10 nodes to 11 gives about 10 of every 11 keys a new owner.

## How it works
Choose the owner with a function whose result depends as little as possible on the other nodes. On a hash ring, nodes and keys are hashed to points on a circle, and a key belongs to the first node point clockwise from it. Place each node at many points (virtual nodes) in proportion to its capacity: this evens out the shares, and a lost node's keys spread over all the others. For replicas, continue around the ring and take the next distinct physical nodes. Two alternatives need no ring. Rendezvous hashing scores every node for a key and takes the highest, which is simple and good for small sets.

## Fits when
- Client-side or proxy routing to a group of cache nodes that changes over time
- Sticky routing where a server keeps useful state for a key, such as rooms, sessions, actors or prompt caches
- Partitioning a peer-to-peer or replicated store with no central directory

## Leave it out when
- Any node can serve any request equally well; use round robin or least-loaded balancing
- Tenants or ranges must be placed deliberately; use a lookup table, as described in sharding
- The store already routes for you, as Redis Cluster or a managed database does
- The owner must be exclusive for correctness; hashing gives a preference, so add heartbeat-lease or distributed-lock

## Costs
- One very popular key still lands on one node
- Callers with different member lists send the same key to different nodes
- Range scans across keys are lost, because neighbouring keys are scattered
- In a data store the moved keys still have to be copied, and reads must work during the copy

## Instead of it
- [Virtual Partitions](virtual-partitions.md): Take a fixed number of partitions with a stored map when you must decide which node holds what, or move data step by step.
- [Load Balancing](load-balancing.md): Spread requests over several interchangeable instances, so that no instance is overloaded while others are idle and the loss of one is hardly noticed.
