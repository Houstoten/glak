# Leader Election

Let equal instances agree on one that performs a coordinating role for a limited term, and replace it automatically when it fails.

Also called: Leader Lease, Active-Standby Election, Master Election

## Problem
Some work should be done by one instance at a time: assigning partitions, running a control loop, ordering writes. One instance is a single point of failure, and several identical ones conflict or repeat work. A fixed choice of leader needs a person when that machine fails.

## How it works
Candidates compete for one record in a strongly consistent store, or vote among themselves with a consensus protocol such as Raft. In the common lease form, the winner holds the record for a limited time and must renew it. If renewal stops, the record expires and another candidate takes over. Each term gets a number that only increases. The leader measures its own term with a monotonic clock, from before the renewal request was sent, and stops work before the term can end elsewhere. That alone is not enough: a process can pause between the check and the write.

## Fits when
- Control loops, schedulers and partition assigners that run as several replicas for availability
- A role held for minutes or longer, with state kept between steps
- Sharded work, with a leader for each shard

## Leave it out when
- Short exclusive access to one record; use a database transaction, optimistic-concurrency-control or distributed-lock
- Independent jobs; let workers claim them from task-queues
- Multi-step workflows that must resume after a crash; durable-execution already does this
- A single replica that the platform restarts is enough

## Costs
- Work stops between a failure and the next election
- The lease alone does not prevent overlap, so safety depends on fencing or idempotent work
- The leader can become a bottleneck
