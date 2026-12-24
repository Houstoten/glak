# Backpressure

Let a slower consumer limit how fast its producer sends, so work in progress stays within a fixed bound instead of piling up in buffers.

Also called: Flow Control, Credit-Based Flow Control, Bounded Buffering

## Seen in these pages
- [Absorb a flood of messages without losing any or blocking normal work](../absorb-a-flood-of-messages.md): Makes the bulk sender wait while its queue is long. Otherwise an import can fill the broker, which then stops all senders.
- [Fill or copy a large live table safely](../backfill-a-large-table.md): Check replica lag and database load between batches, and pause until they recover.
- [Take in a stream of events and count each one once, even after crashes and resends](../ingest-events-without-double-counting.md): Limits batches in progress when storage is slow, so that workers do not run out of memory.
- [Show changes in open browser tabs at once, without gaps after a lost connection](../push-live-updates-to-browsers.md): Limits the events waiting for each connection. When the limit is reached, closes that connection instead of slowing the others. Needed when messages are large or frequent, or many clients are slow.
- [Shed load under pressure](../shed-load-under-pressure.md): Slows senders on long-lived connections by not reading, instead of rejecting.
- [Change a live database schema without stopping the application](../zero-downtime-schema-change.md): Pause the backfill when replicas lag or the database is overloaded. Needed for large tables.

## Problem
When a producer is faster than its consumer, the difference has to go somewhere. With no signal between them it goes into a buffer: a queue, a socket, a list of pending promises. An unbounded buffer hides the mismatch until memory runs out, and long before that each item waits so long that its result is stale.

## How it works
Give each boundary between producer and consumer a fixed limit and a signal that the producer must obey. The signal takes one of three common forms: a blocking or awaited put on a bounded queue; credit, where the consumer states how many items or bytes it can take and the producer never sends more; or pause and resume at a high and a low mark. Return credit when an item has been processed, not when it has been received, so that work in progress counts too.

## Fits when
- Pipelines, file and network streaming, and broker consumers, where the input rate can exceed the processing rate
- Producers that can wait, such as batch jobs, crawlers, replication and exports
- Fan-out inside a process, where starting a task for each item would create unlimited concurrent work

## Leave it out when
- The sender cannot wait or does not listen, as with public request traffic; use load-shedding at the edge
- Only the newest value matters, as with cursor positions; keep the latest value or use throttle
- The goal is a fair share for each customer rather than protection of a slow consumer; use rate-limiting

## Costs
- Slowness spreads upstream and can reach users or stop a shared producer
- Cycles between bounded stages can deadlock when each waits for room in the other
- One slow consumer can hold up others that share the connection, partition or thread
- One unbounded buffer anywhere in the chain defeats the limit

## Instead of it
- [Load Shedding](load-shedding.md): Reject excess work early and cheaply when a server nears its capacity, so the work it accepts still finishes in time to be useful.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Reconciliation](reconciliation.md), [Retry](retry.md), [Autoscaling](autoscaling.md), [Bounded Queue](bounded-queue.md), [Bulkhead](bulkhead.md)
