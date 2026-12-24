# Autoscaling

Let a program compare the measured load with a target for each copy of a service, and add or remove copies between a fixed minimum and maximum.

Also called: Automatic Scaling, Elastic Scaling, Horizontal Pod Autoscaling, Target Tracking, Queue-Based Scaling

## Seen in these pages
- [Absorb a flood of messages without losing any or blocking normal work](../absorb-a-flood-of-messages.md): Sets the number of queue workers from the backlog, with a maximum that the database can carry.
- [Run models on your own or rented GPUs](../run-models-on-your-own-gpus.md): Chooses the number of model servers from running or waiting requests, not from GPU use.
- [Shed load under pressure](../shed-load-under-pressure.md): Adds servers while refused requests protect the ones that already run. Refused requests must count as load.

## In a real project: apache/airflow
Apache Airflow, a program that plans and runs data jobs. Its installation package for Kubernetes can scale the workers that do the jobs.

- What it does: The number of workers follows the tasks in the database, waiting and running, divided by the tasks one worker can do at once. KEDA, a scaler for Kubernetes, asks for this number every 5 seconds.
- Limits: Scaling is off until the owner turns it on, and the normal maximum is 10 workers. The query looks at the number of tasks, not at how long they have waited. Kubernetes chooses which worker is stopped, so long tasks need enough time to finish.
- Running tasks count as load too, so workers are not removed only because nothing waits. https://github.com/apache/airflow/blob/7e1891b9daf8/chart/values.yaml#L773-L782
- A worker that is removed gets 10 minutes to finish its tasks. https://github.com/apache/airflow/blob/7e1891b9daf8/chart/values.yaml#L897-L898
- Only one scaler may control the same workers. https://github.com/apache/airflow/blob/7e1891b9daf8/chart/docs/keda.rst#L58-L61
- 2021-08-05 (pull request, merged): "The existing KEDA query doesn't look at task `queue` so it wil scale up to 1 if there is" The load must contain only work that these workers can do. Tasks for another system had started a worker with nothing to do. https://github.com/apache/airflow/pull/17433

## In a real project: gardener/gardener
Gardener, a system that creates and looks after many Kubernetes clusters. Its own API server, a web service, ran with autoscaling until 2025.

- What it does: The team removed the scaling of the number of copies for this server. It now runs a fixed number, 2 or 3, and only the size of each copy is adjusted automatically.
- Limits: This reason fits services with few callers that keep one connection open for a long time. The same project still scales other servers, such as the Kubernetes API server, by the number of copies.
- The reason is written in the project's documentation. Extra copies would get no work. https://github.com/gardener/gardener/blob/1332d9f73ea8/docs/development/autoscaling-specifics-for-components.md#L47-L51
- The fixed number in the code. The function below it still has a minimum and a maximum. https://github.com/gardener/gardener/blob/1332d9f73ea8/pkg/operator/controller/garden/garden/components.go#L790-L803
- 2025-03-17 (pull request, merged): "Waste of resources since the GAPIs occupy CPU and memory but do not do anything meaningful" GAPIs are the copies of this server. Check that new copies really receive work before you scale their number. https://github.com/gardener/gardener/pull/11684

## Problem
Load changes by hour and season. A fixed number of copies is either too small at the peak or idle at night. People who change the number by hand are asleep during some peaks and forget to remove copies after others.

## How it works
Choose one number that grows with the work and shrinks when copies are added, such as requests in progress for each copy, or jobs in the queue for each copy. Set a target for it from a load test. At a fixed interval, divide the total load by the target, round up, and keep the result between a minimum and a maximum. Go up at once and down slowly, only to the highest need of the last minutes. Unknown data changes nothing. The platform then starts copies, sends them work only when they are ready, and lets a removed copy finish.

## Fits when
- The load changes a lot, and the change lasts longer than the start of a copy
- Copies are equal and replaceable, and they are the measured limit: web servers, queue workers, model servers
- A backlog may wait a known time, so the number of workers can follow it

## Leave it out when
- Load is steady, or two or three copies carry the peak. A fixed number is simpler and has no surprises
- The platform does it already, for example serverless functions or a managed container service. Set its minimum, maximum and target
- The database or an outside quota is the limit. More copies make it worse; look at queries, caching or a limit on parallel work
- Peaks are shorter than the start time of a copy. Keep spare copies, use a queue, or shed load

## Costs
- New copies arrive minutes late if they need a machine, an image or a model first
- More copies put more load on the database and other shared parts, and can make a fault there worse
- The scaler, its measurements and its permissions are one more thing that can fail

## Instead of it
- [Load Shedding](load-shedding.md): If peaks are shorter than the start of a copy, refusing a part of the requests helps and new copies come too late.

## Needs
- [Health Check](health-check.md): New copies may get work only when they are ready. Otherwise each step up causes errors.
- [Metrics Collection](metrics-collection.md): Without a measured load for each copy there is nothing to decide on.

## Special form of
- [Horizontal Scaling](horizontal-scaling.md): Horizontal scaling means many equal copies. Autoscaling is the part that chooses their number by itself.

## Often used together in the pages
[Bounded Queue](bounded-queue.md), [Backpressure](backpressure.md), [Bulkhead](bulkhead.md), [Horizontal Scaling](horizontal-scaling.md), [Metrics Collection](metrics-collection.md), [Idempotent Operations](idempotent-operations.md)
