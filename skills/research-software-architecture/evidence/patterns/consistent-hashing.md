# Consistent Hashing

Map keys to a changing set of nodes so that every client computes the same owner, and adding or removing a node moves only about that node's share of the keys.

Also called: Hash Ring, Ketama Hashing, Rendezvous Hashing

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
