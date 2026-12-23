# Priority Queue

Start urgent queued work before less urgent work, while keeping a limit on how long the less urgent work can wait.

Also called: Prioritized Task Queue, Queue per Priority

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
