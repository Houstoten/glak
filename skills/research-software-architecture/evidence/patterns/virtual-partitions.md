# Virtual Partitions

Split keys into a fixed number of parts, far more than there are servers, and map parts to servers in a table, so that growth moves whole parts and never re-hashes keys.

Also called: Logical Shards, Virtual Buckets, Hash Slots, Pre-Sharding

## Seen in these pages
- [Split data across servers and move it safely](../shard-and-rebalance.md): Uses many more parts than servers, so a part moves whole and most keys stay where they are.

## Problem
If the server is computed from the key, for example hash(key) mod server count, adding one server gives almost every key a new home. Splitting an overloaded server later means reading each row to decide where it goes. A table entry for each key avoids this but becomes huge.

## How it works
Use two steps. First, a pure function maps a key to one of P partitions. P, the hash and the way the key is written as bytes are chosen once and never change. Second, a small versioned table maps each partition to a server. Only this table changes when servers join, leave or fill up. Give each partition its own table, schema, file or key prefix, so that it can be copied, measured and deleted without scanning the others. Rebalancing then means choosing a few partitions and changing their owner, one at a time.

## Fits when
- Data will be split over several servers, and the number of servers is expected to change
- Stateful workers, queues or actors must be spread, and work for one key must stay together

## Leave it out when
- One server with replicas is enough, and no split is planned
- The database already does this, as Redis Cluster, Couchbase, Citus and most managed stores do
- Members come and go often and there is no place for a shared table, as with cache clients; use consistent-hashing
- Requests need key ranges in order; use range partitions that split when they grow

## Costs
- One very large or busy key still sits in one partition, and moving the partition only moves the problem
- Queries and transactions across partitions stay hard, even when both parts are on one server today
- The table becomes critical shared state

## Instead of it
- [Consistent Hashing](consistent-hashing.md): Map keys to a changing set of nodes so that every client computes the same owner, and adding or removing a node moves only about that node's share of the keys.

## Special form of
- [Sharding](sharding.md): Distribute data across multiple storage nodes via horizontal partitioning keyed on a stable attribute, enabling near-linear scalability beyond single-node capacity and throughput limits.

## Often used together in the pages
[Durable Execution](durable-execution.md), [Distributed Lock](distributed-lock.md), [Fencing Token](fencing-token.md), [Heartbeat and Lease](heartbeat-lease.md), [Leader Election](leader-election.md), [Change Data Capture (CDC)](change-data-capture.md)
