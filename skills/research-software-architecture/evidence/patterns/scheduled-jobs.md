# Scheduled Jobs

Start work at planned times, record each planned run as its own durable item, and state what happens when a run is missed, repeated or still going.

Also called: Cron Jobs, Periodic Tasks, Distributed Cron, Job Scheduler

## Problem
Billing, reports, cleanup and synchronisation must run at set times without a user request. A timer inside the application is easy to add, but every replica then fires it, a restart at the wrong moment skips it without notice, and a slow run overlaps the next one. Classic cron ties the schedule to one machine and does not track what it started.

## How it works
Keep schedules as data. A small scheduler computes which planned times have passed since a stored position and writes one run for each, identified by job name and planned time. The unique identity makes a second scheduler harmless. Workers claim and execute runs separately, so the scheduler stays quick. Each run works on the period given by its planned time, not on the current time, so a late run or a rerun processes the same data.

## Fits when
- Work that depends on the calendar, such as invoices, daily reports and expiry of old data
- Regular full passes that repair what event handling missed
- Batch work that is cheaper together than one item at a time

## Leave it out when
- Work should follow an event; react through task-queues or change-data-capture instead of polling often
- Each user or order has its own timer or many steps; use durable-execution
- One machine and harmless repeats; plain cron or a systemd timer is enough
- The platform already offers this, for example a Kubernetes CronJob, and its limits are acceptable

## Costs
- A shared store and a scheduler become part of the critical path
- Work waits for the next planned time, even if the input is ready earlier
- Each job needs decisions about missed runs, overlap and time zone
- Fixed times create load peaks unless they are spread
