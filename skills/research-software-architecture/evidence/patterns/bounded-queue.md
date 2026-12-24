# Bounded Queue

Hold short bursts in a queue with a hard limit on size and on waiting time, and define what happens to work that does not fit.

Also called: Bounded Buffer, Fixed-Size Queue, Queue Limit

## Seen in these pages
- [Absorb a flood of messages without losing any or blocking normal work](../absorb-a-flood-of-messages.md): Sets a limit in messages or bytes for each queue, and a chosen behaviour when it is reached.
- [Run background work in a desktop app](../run-a-background-process-in-a-desktop-app.md): Limits waiting work. For frames, keep only the newest.
- [Run models on your own or rented GPUs](../run-models-on-your-own-gpus.md): Limits how many requests may wait, so that a burst cannot create an endless delay.
- [Shed load under pressure](../shed-load-under-pressure.md): Absorbs short bursts, with a hard limit on length or bytes and on waiting time.
- [Talk with a voice assistant in real time](../talk-with-a-voice-assistant-in-real-time.md): Limits the sound that waits to be played, and lets an interruption empty it at once.
- [Trace a request across services](../trace-a-request-across-services.md): Holds finished spans in limited memory until export, and drops them when it is full. The export part of OpenTelemetry already has one. Build it only in your own exporter.

## Problem
Many queues have no limit unless someone sets one: executor queues, lists of pending promises, log and span buffers, waiters for a connection. When work arrives faster than it leaves, such a queue grows until the process runs out of memory.

## How it works
Give the queue two limits. The size limit, in items or bytes, protects memory. The waiting limit protects usefulness: an item that has waited too long is removed and its caller is told. Work out the size from the wait you accept, not from available memory: size = completion rate x acceptable wait. Then choose one rule for a full queue. Reject the new item when a caller waits for an answer. Make the producer wait when it can slow down (backpressure). Drop and count when the data is optional, such as telemetry. Replace the older entry when only the latest value per key matters.

## Fits when
- Requests wait for a fixed number of workers, connections or slots
- A background sender buffers logs, spans or metrics and must never slow down the request path

## Leave it out when
- Accepted work must survive a crash or a long outage; use task-queues or message-broker, and watch the oldest item's age
- Load is steady and another server can take the request; a concurrency limit without a queue is simpler and faster
- Arrivals exceed capacity all the time; a queue only delays the refusal, so add capacity or shed load

## Costs
- Some valid work is refused or lost during bursts, by design

## Instead of it
- [Task Queues](task-queues.md): Decouple work submission from execution by buffering tasks in a persistent queue and dispatching them to a scalable pool of competing workers that process items asynchronously off the request path.

## Often used together in the pages
[Timeout](timeout.md), [Autoscaling](autoscaling.md), [Metrics Collection](metrics-collection.md), [Idempotent Operations](idempotent-operations.md), [Backpressure](backpressure.md), [Bulkhead](bulkhead.md)
