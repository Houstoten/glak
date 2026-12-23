# Keyed Work Queue

Queue the names of things that need attention, merge repeated names, and never give one name to two workers at the same time.

Also called: Deduplicating Work Queue, Coalescing Queue, Controller Work Queue

## Seen in these pages
- [Keep a running system matching its declared state](../reconcile-desired-state.md): Queues object names, not events. Merges repeats and never gives the same name to two workers of one process at once.

## Problem
Many events can arrive for one object while workers are busy. A plain queue stores each event, so workers repeat the same work and two of them may change one object at once. Dropping an event because the object is already being handled is worse: the running worker may have read the state before that change, so the change is missed.

## How it works
Put a key in the queue, not the event. A worker takes a key and reads the current state for it. The queue tracks two sets. "Dirty" holds keys that need a run, and "processing" holds keys that a worker has now. Adding a dirty key again changes nothing. Taking a key moves it from dirty to processing before the work starts. A key added during its run becomes dirty but is not handed out. When the worker reports done, the key goes back in line if it is dirty. So any number of changes during a run lead to one more run, and different keys still run in parallel.

## Fits when
- Controllers and synchronisers that bring each object to a wanted state
- Rebuilding a cache entry, search document or preview after many small changes to its source
- Only the latest state of each object matters

## Leave it out when
- Every message matters, such as payments or e-mails; use task-queues
- Work must survive a crash and cannot be found again by listing; use a durable queue
- Several processes share the work; partition the keys, elect a leader, or use a broker that keeps one consumer for each key
- One worker and a full pass every minute are fast enough

## Costs
- Needs a way to list all objects, or keys are lost in a restart
- Gives no exclusion between two processes
- The handler cannot know which event caused the run

## Instead of it
- [Task Queues](task-queues.md): Decouple work submission from execution by buffering tasks in a persistent queue and dispatching them to a scalable pool of competing workers that process items asynchronously off the request path.
- [Debounce](debounce.md): Delay execution of a function until a specified quiet period elapses since the last invocation, collapsing bursts of rapid calls into a single effective call.
- [Competing Consumers](competing-consumers.md): Let several identical consumers take messages from one queue, so that each message goes to one of them and more consumers give more throughput.
- [Actor Model](actor-model.md): Structure concurrent systems as isolated lightweight actors that communicate exclusively through asynchronous message passing, eliminating shared mutable state.

## Often used together in the pages
[Reconciliation Loop](reconciliation-loop.md), [Distributed Lock](distributed-lock.md), [Leader Election](leader-election.md), [Retry](retry.md), [Optimistic Concurrency Control](optimistic-concurrency-control.md), [GitOps](gitops.md)
