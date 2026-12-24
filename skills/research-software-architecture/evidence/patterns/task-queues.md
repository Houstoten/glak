# Task Queues

Decouple work submission from execution by buffering tasks in a persistent queue and dispatching them to a scalable pool of competing workers that process items asynchronously off the request path.

Also called: Job Queue, Work Queue, Background Job Queue, Distributed Task Queue, Async Worker Queue

## Seen in these pages
- [Choose where to run an application: one server, managed platform, Kubernetes or functions](../choose-where-to-run-an-application.md): Moves slow work out of the request into a separate worker process.
- [Put business logic in controllers, services, models or the database](../where-business-logic-lives.md): Runs slow work later. The job loads data and calls the same service or model method that other callers use.
- [Answer questions from your own documents, with sources](../answer-questions-from-your-documents.md): Reads, splits and indexes documents in the background, with retries and a visible status.
- [Run background jobs with retries](../background-jobs-with-retries.md): Stores each job durably before the request reports success, and hands it to a worker later.
- [Convert uploaded videos and deliver them](../convert-and-deliver-video.md): Runs conversion outside the web request and shows the state of each job.
- [Import a large file from a user in the background and report the bad rows](../import-a-large-file-from-a-user.md): Runs the import outside the request, in small batches, so that a deploy interrupts seconds of work and not hours.
- [Keep each customer's data separate in one shared application](../isolate-customer-data.md): Carry the tenant id as an explicit job argument, so that workers restore the scope.
- [Let support see what a customer sees](../let-support-see-what-a-customer-sees.md): Carries both identities with each background job, also when the job is tried again.
- [Tell people about events without flooding them](../notify-people-without-flooding-them.md): Moves slow sending out of the user's request, into a separate queue or job for each channel.
- [Read from database replicas without hiding a user's own changes](../read-replicas-without-stale-reads.md): Carry the write position, or a "read from primary" flag, to background jobs that act on fresh rows.
- [Accept webhooks from another company without losing, faking or repeating them](../receive-webhooks-safely.md): Runs the work outside the HTTP request, so that the reply stays fast.
- [Remove code, jobs, endpoints and columns that look unused](../remove-code-that-looks-unused.md): Keeps the old job's code until all queued and delayed copies have been processed.
- [Run models on your own or rented GPUs](../run-models-on-your-own-gpus.md): Holds batch work and other work that nobody waits for, so that a machine can stop without losing it.
- [Run a scheduled job once when several servers are up](../scheduled-jobs-across-servers.md): Runs the work in separate workers, so the scheduler only creates runs and a slow job cannot delay other schedules.
- [Send webhooks to customers' servers reliably and safely](../send-webhooks-reliably.md): Sends from background workers. An unfinished task becomes available again if its worker dies.
- [Translate and dub video or audio](../translate-and-dub-video-or-audio.md): Runs the long work in the background, with progress, retries and a way to stop.
- [Let users upload large files straight to object storage](../upload-large-files-directly-to-storage.md): Runs slow checks such as malware scanning and image processing after "finish", before the file is shown.

## Problem
Applications routinely encounter operations that are too slow or resource-intensive to execute within a synchronous request-response cycle. Report generation, media transcoding, webhook delivery, payment reconciliation, and third-party API calls can each take seconds to minutes.

## How it works
Introduce a durable queue between the components that produce work (producers) and the components that execute it (workers). Producers serialize task descriptors — containing the operation type, parameters, and correlation metadata — and enqueue them without waiting for completion. Workers poll or subscribe to the queue, claim individual tasks via visibility locks or acknowledgment protocols, execute the operation, and signal success or failure.

## Fits when
- Application performs long-running operations that should not block user-facing requests
- Traffic patterns are bursty and downstream services cannot absorb peak load synchronously
- Multiple independent tasks can execute in parallel without mutual coordination
- Failed operations must be retried automatically with configurable back-off policies

## Leave it out when
- Application requires synchronous low-latency responses within the same HTTP cycle
- Tasks have strict ordering dependencies that prevent any parallel execution
- Workload is consistently low enough that direct in-process function calls suffice
- Adding queue infrastructure would be unjustified over-engineering for a simple system

## Costs
- Adds operational complexity requiring queue infrastructure provisioning, monitoring, and capacity management
- Introduces latency between task submission and completion making it unsuitable for real-time responses
- One-way communication requires a separate callback or polling mechanism to return results to producers
- Message ordering is not guaranteed when multiple workers compete requiring idempotent task handlers

## Instead of it
- [Keyed Work Queue](keyed-work-queue.md): Queue the names of things that need attention, merge repeated names, and never give one name to two workers at the same time.
- [Serverless](serverless.md): Delegate infrastructure management to cloud providers, running business logic in ephemeral event-triggered functions and managed services to eliminate server provisioning.
- [Bounded Queue](bounded-queue.md): Hold short bursts in a queue with a hard limit on size and on waiting time, and define what happens to work that does not fit.
- [Event Loop](event-loop.md): Continuously monitor an event queue and dispatch each incoming event to its registered handler on a single thread, enabling high-concurrency non-blocking I/O without thread-per-connection overhead.
- [Thread Pool](thread-pool.md): Run many short tasks on a limited set of reused threads fed from a queue, so that the program does work at the same time without creating a thread for each task.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Heartbeat and Lease](heartbeat-lease.md), [Retry](retry.md), [Fail Open or Fail Closed](fail-open-or-closed.md), [Dead Letter Queue](dead-letter-queue.md), [Direct-to-Storage Upload](direct-to-storage-upload.md)
