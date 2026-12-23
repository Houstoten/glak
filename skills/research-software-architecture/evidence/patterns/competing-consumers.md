# Competing Consumers

Let several identical consumers take messages from one queue, so that each message goes to one of them and more consumers give more throughput.

Also called: Consumer Pool, Shared Queue Consumers

## Seen in these pages
- [Run background jobs with retries](../background-jobs-with-retries.md): Lets several workers take different jobs from one queue at the same time. The claim is atomic, so one job goes to one worker.

## In a real project: rails/solid_queue
Database-backed job queue for Ruby on Rails applications.

- What it does: Many workers read the same table of ready jobs. Each one locks a few rows and skips rows that another worker holds, then moves them to a table of claimed jobs with its process id.
- Limits: It uses a database table instead of a broker. If the database cannot skip locked rows, the code uses a normal lock and workers wait for each other.
- Select, claim and delete happen in one transaction, so a job goes to one worker. https://github.com/rails/solid_queue/blob/b9c646a8486e/app/models/solid_queue/ready_execution.rb#L23-L44
- The lock that lets workers pass each other. https://github.com/rails/solid_queue/blob/b9c646a8486e/app/models/solid_queue/record.rb#L13-L19
- 2023-12-21 (commit): "leading to slow queries using SELECT ... FOR UPDATE." The skipping lock was sometimes replaced by the normal one without an error. Look at the real SQL to be sure. https://github.com/rails/solid_queue/commit/8bbc757d5d13
- 2024-06-11 (commit): "Delete ready_executions by PK instead of job_id when claiming" Claiming and inserting jobs blocked each other in MySQL. Deleting by primary key was an attempt to end that deadlock. https://github.com/rails/solid_queue/commit/408b84c4a2d3

## Problem
One consumer cannot keep up with a queue, and when it stops, all work stops. Adding a second instance is easy, but it changes what the code may assume. Messages no longer finish in order, a message can be processed by two consumers after a crash or a slow run, and a fast consumer can hold many messages that idle ones could have handled.

## How it works
Start several instances of the same consumer on one queue. The broker gives each message to one of them for a limited time and hides it from the others. The consumer confirms the message only after the effect is saved. If it dies or takes too long, the broker gives the message to another. This makes delivery at least once, so handling must be safe to repeat and safe to overlap. Order across the queue is lost. If messages about the same record must stay in order, give the broker a key, so that one consumer at a time handles each key.

## Fits when
- Messages are independent, or depend only on others with the same key
- Load varies and the number of consumers should follow it
- Work must continue when one instance is replaced

## Leave it out when
- Every message must be processed in one global order; use a single active consumer
- Each service needs its own copy of every message; use publish-subscribe, with one queue per service
- One instance with a few threads keeps up and a short pause is harmless
- Only the latest state of each object matters, not every message; use keyed-work-queue

## Costs
- Messages finish in a different order from the one in which they arrived
- The same message can run twice, even at the same time
- A message that always fails visits every consumer until a limit stops it

## Instead of it
- [Keyed Work Queue](keyed-work-queue.md): Take that when messages about the same thing must not run at the same time.
- [Load Balancing](load-balancing.md): Spread requests over several interchangeable instances, so that no instance is overloaded while others are idle and the loss of one is hardly noticed.

## Needs
- [Idempotent Operations](idempotent-operations.md): A worker can stop after the work and before the confirmation, so the same message can run again.

## Often used together in the pages
[Fencing Token](fencing-token.md), [Heartbeat and Lease](heartbeat-lease.md), [Retry](retry.md), [Timeout](timeout.md), [Graceful Shutdown](graceful-shutdown.md), [At-Least-Once Delivery](at-least-once-delivery.md)
