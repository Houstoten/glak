# Horizontal Scaling

Handle more load by running more identical copies of the application behind a load balancer, instead of moving it to a bigger machine.

Also called: Scale Out, More Instances, Stateless Service, Replicas of the Application

## Seen in these pages
- [Choose where to run an application: one server, managed platform, Kubernetes or functions](../choose-where-to-run-an-application.md): Makes the number of copies multiply the database connections, so the page asks for a known maximum.
- [Split a service into several, or keep one with clear parts](../split-or-keep-one-service.md): Is the first answer to load. Run more copies of the same program before splitting it.
- [Absorb a flood of messages without losing any or blocking normal work](../absorb-a-flood-of-messages.md): Adds consumers when the backlog grows, up to a maximum that the database and paid services can carry.
- [Shed load under pressure](../shed-load-under-pressure.md): Adds capacity. Rejecting work covers the time until new copies are ready.

## In a real project: alphagov/forms-deploy
The infrastructure code of GOV.UK Forms, a service for making online government forms.

- What it does: Each web service runs as several equal containers. Alarms on the response time of the slowest 5 percent of requests add or remove copies between a minimum and a maximum.
- Limits: Response time also rises when the database is slow, and then more copies do not help.
- The fixed minimum and maximum, and the steps for adding copies. https://github.com/alphagov/forms-deploy/blob/f1fd3ad78e63/infra/modules/ecs-service/autoscaling.tf#L1-L37
- The alarm on response time that starts more copies. https://github.com/alphagov/forms-deploy/blob/f1fd3ad78e63/infra/modules/ecs-service/autoscaling.tf#L69-L88
- 2023-11-15 (commit): "causes us to run with many more instances than we strictly need" Scaling on processor use from 40 percent added too many copies at medium load. Tests led the team to response time. https://github.com/alphagov/forms-deploy/commit/773f1acf86d5

## In a real project: DFE-Digital/apply-for-teacher-training
The UK service for applying to teacher training, a Ruby on Rails web application.

- What it does: A fixed number of web copies, changed by a pull request before the yearly peak and changed back afterwards.
- Limits: This works because the date of the peak is known. A surprise needs a person.
- Four web copies in normal times, and one copy of the clock process that starts scheduled jobs. https://github.com/DFE-Digital/apply-for-teacher-training/blob/67907e18dbed/terraform/aks/workspace_variables/production.tfvars.json#L10-L15
- 2026-09-25 (pull request, merged): "Scales webapp replicas from 4 to 8" The number was doubled before the new application cycle, with a note to undo it later. It was undone in October. https://github.com/DFE-Digital/apply-for-teacher-training/pull/12380

## Problem
One copy of the application has a limit, and it is a single point of failure. Traffic also changes during the day and the year. A machine that is big enough for the highest peak is idle most of the time, and changing its size usually needs a restart.

## How it works
Make every copy equal and replaceable. Keep sessions, files and jobs in shared services such as a database, a cache or object storage, and nothing important in memory or on the local disk. Any copy can then answer any request. Run at least two, and change the number by hand, by plan or automatically. An autoscaler compares a measured value, such as processor use per copy, with a target and adds or removes copies between a minimum and a maximum.

## Fits when
- The application servers are the measured limit, and requests do not depend on each other
- The service must survive the loss of one machine
- Load changes by day or season

## Leave it out when
- A larger machine or one fixed slow query solves it for the next year. Try that first; it changes nothing in the code
- The database is the limit. More copies make that worse; look at queries, caching or read-replica
- The work must run in one place, such as a scheduler; use leader-election or keep one copy

## Costs
- Local sessions, files, caches and timers no longer work as before
- Every copy opens its own database connections
- New copies need time to start, so a sudden peak still hits the old ones first

## Instead of it
- [Caching](caching.md): Take a cache when many requests ask for the same answer. It removes the work instead of adding copies to do it.

## Often used together in the pages
[Timeout](timeout.md), [Autoscaling](autoscaling.md), [Backpressure](backpressure.md), [Bounded Queue](bounded-queue.md), [Bulkhead](bulkhead.md), [Connection Pooling](connection-pooling.md)
