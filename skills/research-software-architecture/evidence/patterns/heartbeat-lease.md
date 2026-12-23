# Heartbeat and Lease

Give a process a claim that ends by itself unless the process keeps renewing it, so that work held by a crashed or unreachable process becomes free again.

Also called: Lease, Heartbeat, Renewable Lease, Visibility Timeout

## Problem
A worker takes a task, or a node joins a cluster, and then goes silent. If the claim has no end, the task is stuck until a person clears it. If the claim ends too early, a healthy but slow worker loses it and two workers do the same task. Others cannot tell a crash from a long pause or a network fault, because all three look like silence.

## How it works
Grant each claim for a limited time and store its end in one place. The holder sends a heartbeat, a small renewal that moves the end forward, several times within that period. If heartbeats stop, the claim ends without any message from the holder, and another process may take it. The store's clock decides about expiry. The holder keeps its own, earlier limit, counted from before it sent the last successful renewal, and stops working when that limit passes. Each new claim gets a higher attempt number.

## Fits when
- Workers claim tasks that take longer than a few seconds and may crash halfway
- Nodes, partitions or roles must move to another member after a failure
- Records should vanish with their owner, for example in a service registry

## Leave it out when
- The work fits in one database transaction; a row lock is released when the connection ends
- A broker or workflow engine already does this; set its option
- The resource must never have two users and cannot check a token

## Costs
- Work is idle between the failure and the end of the lease
- Two holders can overlap for a time, so the lease alone does not protect data
- If the store is down, healthy holders lose their leases too
- The heartbeat runs beside the work, which adds cancellation and races
