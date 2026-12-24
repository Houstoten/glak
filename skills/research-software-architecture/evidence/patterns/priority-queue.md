# Priority Queue

Start urgent queued work before less urgent work, while keeping a limit on how long the less urgent work can wait.

Also called: Prioritized Task Queue, Queue per Priority

## Seen in these pages
- [Convert uploaded videos and deliver them](../convert-and-deliver-video.md): Makes the first playable quality before the others, and new uploads before old videos.
- [Delete everything about a user or customer, in every store, and be able to show it](../delete-a-users-data-completely.md): The Mastodon example sends delete messages to followers and relays through the normal queue and to all other servers through a low-priority queue.

## In a real project: kubernetes-sigs/controller-runtime
Go library used to build Kubernetes controllers.

- What it does: After a restart a controller must look at every object again. Its queue gives these unchanged objects a low priority, so new changes by users are handled first.
- Limits: The order is strict: higher priority first, then oldest first. We saw no aging in the ordering code, so steady urgent work can hold back the rest. The same object is queued only once.
- The whole ordering rule. https://github.com/kubernetes-sigs/controller-runtime/blob/2d47743cb31c/pkg/controller/priorityqueue/priorityqueue.go#L580-L585
- Objects from the first listing, and updates without a change, get the low priority. https://github.com/kubernetes-sigs/controller-runtime/blob/2d47743cb31c/pkg/handler/eventhandler.go#L216-L246
- 2024-12-06 (commit): "de-prioritize events originating from the initial listwatch and from periodic resyncs." The priority follows from where the work comes from. Users of the library do not have to choose a number. https://github.com/kubernetes-sigs/controller-runtime/commit/aea2e32a9365
- 2026-01-02 (pull request, merged): "items should be ordered by priority first, and by enqueue time (FIFO) within the same priority." The order was not always kept when the priority of a waiting item changed. Test that case. https://github.com/kubernetes-sigs/controller-runtime/pull/3408

## Problem
A password reset email waits behind 50,000 newsletter emails because one queue serves them in order of arrival. Adding a priority number seems to solve it, but new problems follow. Low-priority work may never run, urgent work still waits when all workers are busy with long jobs, and soon every team marks its jobs as urgent.

## How it works
Define two to four classes by how long each may wait, not by how important it feels. Give each class its own queue, and reserve some workers for the urgent one, so that long jobs cannot occupy them all. The other workers serve all classes with weights, or by deadline: the time of arrival plus the class's allowed wait. Both ways let low-priority work run in the end. By deadline, however, overdue bulk work goes before new urgent work, so in a long backlog only the reserved workers protect the urgent class.

## Fits when
- Work with clearly different allowed waits shares the same workers
- Backlogs occur regularly, for example from batches or after an outage

## Leave it out when
- The queue is normally empty; with no backlog, priority changes nothing
- One customer's volume delays the others; that is fairness between tenants, so use fair-queuing. If you need both, separate the classes first and share each class fairly
- The two kinds of work can have separate queues and workers without waste; use plain queues or bulkhead
- Excess requests should be refused and not delayed; use load-shedding

## Costs
- Order between classes is lost, so related messages can overtake each other
- Low-priority work can starve if nothing limits its wait
- Each class needs its own capacity, metrics and alert

## Instead of it
- [Fair Queuing](fair-queuing.md): Take that when the problem is one customer who fills the queue, not work of different urgency.

## Special form of
- [Task Queues](task-queues.md): A task queue in which urgency, not only arrival time, decides what runs next.

## Often used together in the pages
[Retry](retry.md), [Orphan Cleanup](orphan-cleanup.md), [Idempotent Operations](idempotent-operations.md), [Fan-Out / Fan-In](fan-out-fan-in.md), [Process Isolation](process-isolation.md), [Content Delivery Network (CDN)](cdn.md)
