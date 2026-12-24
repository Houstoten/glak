# Heartbeat and Lease

Give a process a claim that ends by itself unless the process keeps renewing it, so that work held by a crashed or unreachable process becomes free again.

Also called: Lease, Heartbeat, Renewable Lease, Visibility Timeout

## Seen in these pages
- [Answer questions from your own documents, with sources](../answer-questions-from-your-documents.md): Lets one worker at a time write a document's passages, and makes a worker stop when it loses its turn. It cannot stop a write that was already sent. Needed only when several workers index at the same time.
- [Run background jobs with retries](../background-jobs-with-retries.md): Makes a worker's claim on a job expire, so a job held by a dead worker returns to the queue. The heartbeat part is needed only when jobs can outlast a short lease.
- [Convert uploaded videos and deliver them](../convert-and-deliver-video.md): Gives a job to another worker when the first one is silent for too long.
- [Elect one leader among several servers](../elect-one-leader.md): Gives leadership an end time, so a dead leader is replaced and a cut-off leader knows when to stop.
- [Import a large file from a user in the background and report the bad rows](../import-a-large-file-from-a-user.md): Records when the import last made progress, so an import whose worker died can be found and continued.
- [Keep players in sync in a multiplayer game](../keep-players-in-sync.md): Notices a lost player within a known time and keeps the place in the match for a limited time.
- [Run a long workflow that survives crashes](../long-running-workflow-that-survives-crashes.md): Gives one server temporary ownership of a workflow or a group of workflows, which reduces conflicts and is needed for cached state. Heartbeats from a long step also show a dead worker before the step's full timeout.
- [Make a request safe to repeat](../make-a-request-safe-to-repeat.md): Lets a claim expire, so that a crash in the middle does not block the key forever.
- [Measure what each item, request or customer costs](../measure-what-each-item-or-customer-costs.md): Lets a claim end after a crash, so that another worker can continue.
- [Show changes in open browser tabs at once, without gaps after a lost connection](../push-live-updates-to-browsers.md): Sends regular small messages. Each side treats the connection as dead if none arrives within a time limit, even if it still looks open.
- [Accept webhooks from another company without losing, faking or repeating them](../receive-webhooks-safely.md): Claims a saved event for a limited time only, so another worker takes over if the first one dies. Needed only when you process from your own table. A job queue already does this.
- [Run a scheduled job once when several servers are up](../scheduled-jobs-across-servers.md): Makes the claim on a started run expire, so a run whose server died is taken over or reported. Heartbeats extend the claim while a long job is alive. Needed when another server must take over a run that stopped halfway.
- [Split data across servers and move it safely](../shard-and-rebalance.md): Makes an owner stop by itself when it loses contact, so a part can move away from a server that does not answer.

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

## Instead of it
- [Pessimistic Locking](pessimistic-locking.md): Lock data before reading it for a change, so that competing transactions wait or fail at once instead of overwriting each other or redoing finished work.
- [Health Check](health-check.md): Expose dedicated HTTP endpoints that report a service's operational status so orchestrators, load balancers, and monitoring systems can detect failures and route traffic only to healthy instances.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Fencing Token](fencing-token.md), [Retry](retry.md), [Task Queues](task-queues.md), [Distributed Lock](distributed-lock.md), [Timeout](timeout.md)
