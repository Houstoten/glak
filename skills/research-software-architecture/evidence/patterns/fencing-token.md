# Fencing Token

Number each period of ownership, and have the protected resource refuse requests from an earlier period, so a former owner cannot change data after it was replaced.

Also called: Fencing Epoch, Ownership Epoch, Sequencer, Generation Number

## Seen in these pages
- [Run background jobs with retries](../background-jobs-with-retries.md): Lets other systems reject writes from an older attempt. Needed when the job's effects cannot be made safe to repeat with a key.
- [Elect one leader among several servers](../elect-one-leader.md): Marks each term of leadership, so the receiver or the storage can refuse commands from an earlier leader.
- [Import a large file from a user in the background and report the bad rows](../import-a-large-file-from-a-user.md): Gives each run a new id and ignores jobs from an older run. Needed when a person or a timer can restart an import whose old job may still be alive.
- [Run a long workflow that survives crashes](../long-running-workflow-that-survives-crashes.md): Adds a growing ownership number to every write. Required once a server owns a group of workflows and keeps their state in memory.
- [Measure what each item, request or customer costs](../measure-what-each-item-or-customer-costs.md): Numbers the owners of a claim, so that a late worker cannot overwrite a newer result.
- [Run a scheduled job once when several servers are up](../scheduled-jobs-across-servers.md): Stops a paused former owner from writing after another server took over the run.
- [Split data across servers and move it safely](../shard-and-rebalance.md): Gives each ownership period a number, so late commands, writes and reports from an earlier period are refused by whoever knows the newer number.

## Problem
A lock, lease or election picks one owner, but it cannot recall requests from the previous one. A process can pause after it checked its lease, or its write can sit in a network queue, and arrive after a new owner has started. The old owner is not faulty and does not know that it was replaced.

## How it works
Take a number from the same atomic step that grants ownership, and make each grant's number higher than all earlier ones for that resource. Send it with every request that has an effect. The resource durably stores the highest number it has accepted, and refuses a lower one in the same atomic step as the write. A new owner first registers its number at the resource, then reads state, then works. Registering first shuts out the old owner before the new one bases a decision on what it read. A refused owner stops; it does not fetch a new number and resend the old work.

## Fits when
- A lock, lease, leader or shard owner writes to something outside the store that granted the role
- An owner keeps state in memory and would overwrite newer data from it
- Commands can be delayed or reordered, for example "open shard" and "close shard" during a move

## Leave it out when
- The lock and the data are in one database transaction; a row lock held until commit already excludes others
- Each write depends only on the version of one record; use optimistic-concurrency-control
- A repeated or late run is harmless, or a key makes it so; use idempotent-operations
- The receiver cannot compare numbers, as with most third-party APIs; use its idempotency key or conditional request

## Costs
- Every write path to the resource needs the check; one path without it removes the protection
- The counter becomes data that must survive failover, restore and cleanup
- Effects that already left the resource, such as a sent e-mail, are not undone
- An owner that stores and serves the data itself is not stopped by a number it has not heard about, and it can still answer reads from old state. Moving such a shard needs a confirmed stop or a lease as well

## Instead of it
- [Optimistic Concurrency Control](optimistic-concurrency-control.md): Detect conflicting concurrent modifications at commit time by comparing version markers rather than holding locks, enabling lock-free read access and retrying only when stale writes are discovered.

## Needs
- [Atomic Read-Modify-Write](atomic-read-modify-write.md): Send the store one operation that reads the current value, decides and writes the result as a single step, so concurrent callers cannot act on the same old value.

## Often used together in the pages
[Heartbeat and Lease](heartbeat-lease.md), [Idempotent Operations](idempotent-operations.md), [Retry](retry.md), [Timeout](timeout.md), [Task Queues](task-queues.md), [Leader Election](leader-election.md)
