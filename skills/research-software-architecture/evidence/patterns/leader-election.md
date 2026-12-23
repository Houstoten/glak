# Leader Election

Let equal instances agree on one that performs a coordinating role for a limited term, and replace it automatically when it fails.

Also called: Leader Lease, Active-Standby Election, Master Election

## Seen in these pages
- [Elect one leader among several servers](../elect-one-leader.md): Chooses one candidate through an atomic operation in a consistent store, and tells the others when to try again.
- [Keep a running system matching its declared state](../reconcile-desired-state.md): Lets one copy of the controller act while others stand by. You need this, or a lock for each object, as soon as two copies can run, even briefly during an update.
- [Run a scheduled job once when several servers are up](../scheduled-jobs-across-servers.md): Lets one server do the scheduling and others take over. It reduces wasted work but does not replace the unique run key.
- [Split data across servers and move it safely](../shard-and-rebalance.md): Keeps one coordinator in charge of placement, when several could run.
- [Keep an application usable without a connection and send the changes later](../work-offline-and-sync-later.md): Lets only one of several open browser tabs send the queue.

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

## Instead of it
- [Optimistic Concurrency Control](optimistic-concurrency-control.md): Detect conflicting concurrent modifications at commit time by comparing version markers rather than holding locks, enabling lock-free read access and retrying only when stale writes are discovered.
- [Durable Execution](durable-execution.md): Execute long-running multi-step processes as journaled workflows that resume from the last checkpoint after any crash, redeploy, or outage without redoing completed work.

## Needs
- [Heartbeat and Lease](heartbeat-lease.md): Give a process a claim that ends by itself unless the process keeps renewing it, so that work held by a crashed or unreachable process becomes free again.

## Often used together in the pages
[Optimistic Concurrency Control](optimistic-concurrency-control.md), [Idempotent Operations](idempotent-operations.md), [Fencing Token](fencing-token.md), [Heartbeat and Lease](heartbeat-lease.md), [Distributed Lock](distributed-lock.md), [Retry](retry.md)
