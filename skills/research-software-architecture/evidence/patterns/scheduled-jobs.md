# Scheduled Jobs

Start work at planned times, record each planned run as its own durable item, and state what happens when a run is missed, repeated or still going.

Also called: Cron Jobs, Periodic Tasks, Distributed Cron, Job Scheduler

## Seen in these pages
- [Back up data and prove that you can restore it](../back-up-and-prove-you-can-restore.md): Starts backups, clean-up and restore tests at set times.
- [Build pipeline steps that can run again and fill in past days](../build-pipeline-steps-that-can-run-again.md): Gives each run its window as an input, and has a rule for missed and overlapping runs. See scheduled-jobs-across-servers.
- [Measure what each item, request or customer costs](../measure-what-each-item-or-customer-costs.md): Fetches late prices, finds unfinished rows and builds daily totals.
- [Tell people about events without flooding them](../notify-people-without-flooding-them.md): Keeps waiting notifications in the database with a due time, and sends everything due for one person together.
- [Stop two users from booking the same thing or overwriting each other's changes](../prevent-double-booking-and-lost-edits.md): Cleans up expired holds. Correctness must not depend on this job running on time.
- [Show reports and dashboards without slowing the live application](../reports-without-slowing-the-live-app.md): Refreshes prepared tables and saved reports in the background, away from user requests.
- [Run a scheduled job once when several servers are up](../scheduled-jobs-across-servers.md): Keeps schedules and runs as data, and states what happens to times missed during downtime (skip, run the latest, or run all) and to a run that overlaps the previous one.
- [Generate and deliver scheduled reports written by an LLM](../write-scheduled-reports-with-an-llm.md): Creates one run for each customer and period, also when several servers or schedulers are up.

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

## Instead of it
- [Durable Execution](durable-execution.md): Execute long-running multi-step processes as journaled workflows that resume from the last checkpoint after any crash, redeploy, or outage without redoing completed work.
- [Change Data Capture (CDC)](change-data-capture.md): Capture row-level database mutations from the transaction log and propagate them as an ordered event stream to downstream consumers in near real-time, eliminating dual-write hazards and batch ETL latency.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Reconciliation](reconciliation.md), [Pessimistic Locking](pessimistic-locking.md), [Read Replica](read-replica.md), [Distributed Lock](distributed-lock.md), [Checkpointing](checkpointing.md)
