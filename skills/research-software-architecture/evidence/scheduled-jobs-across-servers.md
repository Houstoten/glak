# Run a scheduled job once when several servers are up

Start a job at set times while several identical servers are running. Each scheduled run is created once, a dead server does not stop the schedule, and missed times are handled by a rule you chose.

## In short

**Usual way:** Most teams use the scheduler of their framework or platform. Either exactly one scheduler process runs, as with Celery beat, or every server runs it and a shared lock lets one server start the job, as in Laravel. We are fairly sure of this from the documentation; we found no survey. A run that is missed or repeated now and then is usually accepted. You need saved runs with a unique key when a missed or double run costs money.

**Simpler option:** Look at your framework first. Many can run a scheduled task on one server only with a shared lock, for example Laravel. Others, such as Celery, expect exactly one scheduler process. That is enough for most jobs. For runs that are costly or must not happen twice: Let every server wake up on the same timer and try to insert a row with a unique key of job name plus scheduled time. The server whose insert succeeds runs the job, and the others stop. This needs one table and no leader election. A crash loses that run, and so does a time when all servers are down. Add an expiry to the claim when another server must pick up a lost run.

**Too much when:** Only one instance ever runs, including during deploys. A local timer or system cron is enough. The job is harmless to repeat, such as deleting expired rows. Let every server run it at a random offset.

**Traps:**
- **Each scheduled time creates at most one run, however many servers are awake.** Without idempotent-operations (the unique run key), two servers that wake together both start the job. The customer gets two invoices. Leader election alone does not prevent this, because an old leader can still be finishing.
- **A crash between creating the run and updating the schedule neither repeats the run nor blocks the schedule.** Without idempotent-operations, the restarted scheduler creates the run again. If the duplicate is treated as a fatal error instead of as already done, the scheduler fails on every loop and no later run starts.
- **A run whose server died is finished by another server or reported as failed within a bounded time.** Without heartbeat-lease, the run is marked as started forever. The nightly report is missing, and a rule against overlapping runs may also block every later night.
- **A run that is taken over does not repeat its visible effects.** Without idempotent-operations inside the job, a server that sent half of the invoices and died is replaced by one that sends them all again. The unique run key does not help here, because it is still the same run.

**Try first:** Run five servers with the same schedule and synchronised clocks for 50 scheduled times. Expect: Exactly 50 runs exist, one for each scheduled time.

**Sources:**
- Laravel documentation, running tasks on one server: "The first server to obtain the task will secure an atomic lock on the job to prevent other servers from running the same task at the same time" https://laravel.com/docs/12.x/scheduling
- Slack, a team chat company, 2023: Slack ran all scheduled scripts on one server for years and moved to bigger servers as they grew. Now one chosen instance only starts the jobs, others wait to take over, and a job queue does the work. A table row for each run shows its state and stops a second copy while one still runs. https://slack.engineering/executing-cron-scripts-reliably-at-scale/
- kubernetes/kubernetes: The comment explains the crash window. The Job name is built from the CronJob name and the scheduled minute. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/pkg/controller/cronjob/cronjob_controllerv2.go#L675-L701
- apache/airflow: Each scheduler locks a small batch of due workflows and skips those another scheduler holds. https://github.com/apache/airflow/blob/db2186e71cc3/airflow-core/src/airflow/models/dag.py#L836-L859
- grafana/grafana: Every server calls this on its own timer. It skips recent runs, tries to take the lock, and runs only if it won. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/infra/serverlock/serverlock.go#L42-L79

## Fits when
- Several copies of the application run, and each one would start its own timer.
- A duplicate run is visible or costly, such as invoices, reports, emails or billing.
- The schedule must continue when any one server dies or is replaced.

## Too much when
- Only one instance ever runs, including during deploys. A local timer or system cron is enough.
- The job is harmless to repeat, such as deleting expired rows. Let every server run it at a random offset.
- Your platform already has a managed scheduler that calls an endpoint. Use it, and keep the unique run key.

## Simpler option
Look at your framework first. Many can run a scheduled task on one server only with a shared lock, for example Laravel. Others, such as Celery, expect exactly one scheduler process. That is enough for most jobs. For runs that are costly or must not happen twice: Let every server wake up on the same timer and try to insert a row with a unique key of job name plus scheduled time. The server whose insert succeeds runs the job, and the others stop. This needs one table and no leader election. A crash loses that run, and so does a time when all servers are down. Add an expiry to the claim when another server must pick up a lost run.

## What most teams do
Most teams use the scheduler of their framework or platform. Either exactly one scheduler process runs, as with Celery beat, or every server runs it and a shared lock lets one server start the job, as in Laravel. We are fairly sure of this from the documentation; we found no survey. A run that is missed or repeated now and then is usually accepted. You need saved runs with a unique key when a missed or double run costs money.

**The examples below:** Grafana's small lock in a shared database is closest to the usual way. Kubernetes and Airflow are schedulers for other people's jobs, so they keep much more state. An ordinary team would use one of them, not copy it.
- Laravel documentation, running tasks on one server (official docs): "The first server to obtain the task will secure an atomic lock on the job to prevent other servers from running the same task at the same time" A common framework solves this with one method call and a shared lock. https://laravel.com/docs/12.x/scheduling
- Celery documentation, periodic tasks (official docs): "You have to ensure only a single scheduler is running for a schedule at a time, otherwise you'd end up with duplicate tasks." The usual Celery setup is one scheduler process, with no election between servers. https://docs.celeryq.dev/en/stable/userguide/periodic-tasks.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Slack, a team chat company, 2023:** Slack ran all scheduled scripts on one server for years and moved to bigger servers as they grew. Now one chosen instance only starts the jobs, others wait to take over, and a job queue does the work. A table row for each run shows its state and stops a second copy while one still runs. "with one box running, any issues with provisioning, rotation, or configuration would bring the service to a halt" **For you:** One server with cron went a long way even at Slack. The table of runs is worth copying early, because it also shows you what ran and what failed. https://slack.engineering/executing-cron-scripts-reliably-at-scale/
- **Adam Wiggins, a founder of the hosting company Heroku, 2010:** He describes what happens when an app with cron moves to several servers: it needs shared locks, and somebody must clean up the old ones. He prefers one separate process that only puts jobs into a queue, so no lock is needed. "What was a one-line cronjob can quickly balloon into a whole mess of pidfiles, locks, and cleanup code." **For you:** If you already have a job queue, one scheduler process is the simplest answer. You must make sure that exactly one runs and that it is started again when it dies. https://adam.herokuapp.com/past/2010/4/13/rethinking_cron/

## Patterns in it
- [Scheduled Jobs](patterns/scheduled-jobs.md): Keeps schedules and runs as data, and states what happens to times missed during downtime (skip, run the latest, or run all) and to a run that overlaps the previous one.
- [Idempotent Operations](patterns/idempotent-operations.md): Gives each run a fixed key (job name plus scheduled time) with a unique constraint, so creating it twice has no effect. The job uses the same key for its own effects, so a run that is taken over does not repeat them.
- [Heartbeat and Lease](patterns/heartbeat-lease.md) (optional): Makes the claim on a started run expire, so a run whose server died is taken over or reported. Heartbeats extend the claim while a long job is alive. Needed when another server must take over a run that stopped halfway.
- [Leader Election](patterns/leader-election.md) (optional): Lets one server do the scheduling and others take over. It reduces wasted work but does not replace the unique run key.
- [Fencing Token](patterns/fencing-token.md) (optional): Stops a paused former owner from writing after another server took over the run.
- [Task Queues](patterns/task-queues.md) (optional): Runs the work in separate workers, so the scheduler only creates runs and a slow job cannot delay other schedules.
- [Optimistic Concurrency Control](patterns/optimistic-concurrency-control.md) (optional): Moves the next run time forward only if nobody has changed it since it was read. Grafana takes its lock in the same way, with a version number. Needed when a server that was thought dead may come back and still write.
- [Pessimistic Locking](patterns/pessimistic-locking.md) (optional): Locks the rows of due schedules, so that several schedulers share the work. Airflow does this and skips rows that another scheduler holds.
- [Distributed Lock](patterns/distributed-lock.md) (optional): Lets one server at a time do periodic work that has no fixed scheduled time. Grafana keeps this lock in the shared database.

## Related pages
- [Elect one leader among several servers](elect-one-leader.md)
- [Run a long workflow that survives crashes](long-running-workflow-that-survives-crashes.md)
- [Accept webhooks from another company without losing, faking or repeating them](receive-webhooks-safely.md)
- [Measure what each item, request or customer costs](measure-what-each-item-or-customer-costs.md)

## How it fits together
Our summary, not evidence.
1. Store each schedule with its time zone, its next run time, and its rules for missed and overlapping runs.
2. Every server, or an elected leader, regularly looks for schedules whose next run time has passed. Use the database clock.
3. Work out which scheduled time to run, following the schedule's rule for missed runs.
4. In one transaction, insert the run with the unique key of job name plus scheduled time, and move the next run time forward only if it still has the value that was read. A slow server must not move it back.
5. If the run already exists, do not treat it as an error. Make sure the next run time has moved forward, then continue.
6. Run the job under a lease, or hand it to a queue. Extend the lease while the job is running, and use the run key for the job's effects.
7. Record success or failure on the run. A sweeper retries or reports runs whose lease expired.
8. Alert when a schedule has had no successful run for longer than expected.

## What must stay true
- **Each scheduled time creates at most one run, however many servers are awake.** Without idempotent-operations (the unique run key), two servers that wake together both start the job. The customer gets two invoices. Leader election alone does not prevent this, because an old leader can still be finishing.
- **A crash between creating the run and updating the schedule neither repeats the run nor blocks the schedule.** Without idempotent-operations, the restarted scheduler creates the run again. If the duplicate is treated as a fatal error instead of as already done, the scheduler fails on every loop and no later run starts.
- **A run whose server died is finished by another server or reported as failed within a bounded time.** Without heartbeat-lease, the run is marked as started forever. The nightly report is missing, and a rule against overlapping runs may also block every later night.
- **A run that is taken over does not repeat its visible effects.** Without idempotent-operations inside the job, a server that sent half of the invoices and died is replaced by one that sends them all again. The unique run key does not help here, because it is still the same run.
- **After downtime, the number of catch-up runs is known in advance.** Without scheduled-jobs and its rule for missed runs, a weekend outage of a five-minute job either starts hundreds of runs at once on Monday, or silently skips a run that finance needed.

## Tests worth having
- **All servers wake together:** Run five servers with the same schedule and synchronised clocks for 50 scheduled times. Expect: Exactly 50 runs exist, one for each scheduled time.
- **Crash after creating the run:** Kill the scheduler after the run is inserted but before the next run time is saved. If both are in one transaction, kill it just before the commit. Expect: After restart there is one run for that time, and the next scheduled time also runs.
- **Crash while the job runs:** Send SIGKILL to the server running the job after half of its effects, and leave the other servers up. Expect: After the lease ends, the run is taken over or marked as failed with an alert. No effect is repeated. The next scheduled run is not blocked.
- **Long pause of the owner:** Suspend the process that owns the run for longer than its lease, let another server take over, then resume the first. Expect: With fencing-token, the resumed process cannot overwrite the result or release the new owner's claim. Without it, this test shows the overlap you accept.
- **Outage longer than several intervals:** Stop all servers for ten intervals, then start them together. Expect: The number of catch-up runs matches the policy exactly.
- **Clock change:** Schedule a job at 02:30 local time and run through both daylight saving changes with a fake clock. Expect: The job runs as documented on both days, and never twice for the same key.

## kubernetes/kubernetes
Kubernetes, the container orchestrator. The code is the CronJob controller, which creates a Job object for each scheduled time. License: Apache-2.0.

**Limits of this example:** It creates one Job object per scheduled time, but the containers of that Job may still run more than once. After downtime only the most recent missed time is started. The Forbid rule for overlapping runs is best effort, as a code comment admits. Job names use whole minutes, so schedules finer than a minute do not fit.

**Code and documents:**
- The comment explains the crash window. The Job name is built from the CronJob name and the scheduled minute. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/pkg/controller/cronjob/cronjob_controllerv2.go#L675-L701
- An existing Job is treated as an earlier success. The controller checks who owns it and repairs its own status. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/pkg/controller/cronjob/cronjob_controllerv2.go#L626-L665
- The overlap rule relies on a status that may be out of date. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/pkg/controller/cronjob/cronjob_controllerv2.go#L596-L610
- Only the most recent missed time is returned, and a long gap is estimated instead of listed one by one. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/pkg/controller/cronjob/utils.go#L132-L181
- The controllers run under leader election, on top of the fixed Job name. https://github.com/kubernetes/kubernetes/blob/be76cbd32f69/cmd/kube-controller-manager/app/controllermanager.go#L422-L455

**What the authors wrote** (the part after the quote is our reading):
- 2016-08-11 (pull request, merged): "Name the job created by scheduledjob (sj) deterministically with sj's name and a hash of job's scheduled time." Within days of the first version, the authors made the name predictable. The code comment gives the reason, which is a restart between creating the Job and saving the status. https://github.com/kubernetes/kubernetes/pull/30420
- 2016-11-15 (pull request, merged): "If you generate more than ~20 PODs you will start having collisions." The first key was a weak hash, and the authors show different times getting the same name. The authors replaced it with the time itself. https://github.com/kubernetes/kubernetes/pull/36812
- 2017-01-09 (pull request, merged): "the user has no way to configure anything to ensure that his CronJob will not get stuck" The old code gave up after 100 missed times, so a long gap could leave the schedule stuck. With this change a user who sets a start deadline limits how far back the controller looks. Schedules without a deadline were not fixed here. https://github.com/kubernetes/kubernetes/pull/39608
- 2023-09-14 (pull request, merged): "we should treat the AlreadyExist error as a non-requeuable error" Seven years later, the case "created but not recorded" could still make the controller retry continuously and delay later runs. A duplicate now leads to a status repair. https://github.com/kubernetes/kubernetes/pull/120649

## apache/airflow
Apache Airflow, a workflow scheduler. The code lets several schedulers create runs at the same time with no leader. License: Apache-2.0.

**Limits of this example:** There is no leader. All schedulers are active and share work through database row locks. On databases without the needed lock support the locks are skipped, and the project does not support several schedulers there. By default, older missed times are not caught up (the catchup setting). Partitioned workflows use a partition key instead of a scheduled date. Runs are created in batches, and a TODO in the code says that a database error for one workflow can affect the rest of the batch.

**Code and documents:**
- Each scheduler locks a small batch of due workflows and skips those another scheduler holds. https://github.com/apache/airflow/blob/db2186e71cc3/airflow-core/src/airflow/models/dag.py#L836-L859
- The database refuses a second run for the same workflow and scheduled date, even if the locking fails. The rule does not apply to runs without a date. https://github.com/apache/airflow/blob/db2186e71cc3/airflow-core/src/airflow/models/dagrun.py#L397-L401
- If the run exists, the scheduler only moves the next date forward. https://github.com/apache/airflow/blob/db2186e71cc3/airflow-core/src/airflow/jobs/scheduler_job_runner.py#L4016-L4028
- Schedulers with an old heartbeat are marked failed. Their tasks are adopted or reset under row locks. https://github.com/apache/airflow/blob/db2186e71cc3/airflow-core/src/airflow/jobs/scheduler_job_runner.py#L5380-L5454

**What the authors wrote** (the part after the quote is our reading):
- 2020-10-09 (commit): "Use row-level locks to ensure schedulers don't stomp on each other" The authors chose locks in the database they already required. Our interpretation is that this avoided a separate coordination service. https://github.com/apache/airflow/commit/73b9163a8f55
- 2021-02-01 (commit): "the Scheduler falls in a loop because it will not try to create the Dag Run again" A scheduler killed between creating the run and moving the next date hit the unique constraint on every restart. The constraint prevented the duplicate, but the code also had to treat it as already done. https://github.com/apache/airflow/commit/594069ee061e
- 2026-03-13 (issue): "results in two DAG runs being created for the same consumer DAG" This report is about runs started by data events, not by time. Our interpretation is that such runs have no scheduled date to act as a unique key, so correctness depended on locking alone. The report blames a missing row lock, and the code we checked now locks those rows. https://github.com/apache/airflow/issues/63507
- 2026-01-19 (pull request, merged): "2 or more different schedulers might read the same set of ADRQs and attempt to create more then 1 Dag run" The fix for the report above. ADRQ is the table with waiting data events. Its rows are now locked before a run is created. https://github.com/apache/airflow/pull/60773
- 2026-06-10 (issue, comment): "which prevents the HA race condition described here" The same race existed in a second code path, for partitioned data, and was reported after the first fix had been released. The reporter says that a rewrite with a row lock solved it. Without a unique key, every path that creates runs needs its own correct lock. https://github.com/apache/airflow/issues/68045#issuecomment-4674736752

## grafana/grafana
Grafana, a monitoring dashboard server. The code is its small server lock, used for periodic work when several Grafana servers share a database. License: AGPL-3.0-only.

**Limits of this example:** It works with minimum intervals, not calendar times, so there is no key per scheduled run. It compares times from each server's own clock, not the database clock. LockAndExecute records the run before doing it, so a crash loses that run until the next interval. LockExecuteAndRelease has no heartbeat or fencing. Its timeout must be longer than any run, and the release deletes the lock by name without checking the owner.

**Code and documents:**
- Every server calls this on its own timer. It skips recent runs, tries to take the lock, and runs only if it won. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/infra/serverlock/serverlock.go#L42-L79
- The lock is one conditional update on a version number. Only one server can change the row. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/infra/serverlock/serverlock.go#L104-L128
- The second form allows one run at a time. The comment says that safety depends on choosing a long enough timeout. https://github.com/grafana/grafana/blob/c1dd62687c58/pkg/infra/serverlock/serverlock.go#L209-L243

**What the authors wrote** (the part after the quote is our reading):
- 2018-12-12 (pull request, merged): "certain functions are only runned once even when Grafana is running in HA mode" The authors built a small lock on the shared database for this need. https://github.com/grafana/grafana/pull/14468
- 2022-08-08 (pull request, merged): "This is a problem when a function actually needs to be executed multiple times, but only one concurrent." Once per interval and one at a time are different promises. The authors added a second function for the second promise. https://github.com/grafana/grafana/pull/53417
- 2025-10-16 (pull request, merged): "if context is cancelled (server shutdown) before a lock has been released, other instances will need to wait for the lock TTL to expire." Normal shutdowns left locks behind. The release now ignores the cancelled context. https://github.com/grafana/grafana/pull/112535
- 2026-08-12 (pull request, merged): "it makes ordinary contention look like a failure" Servers that lost the race to create a new lock row got an error from LockAndExecute. They now read the row again and let the version check decide. The change also retries database deadlocks. LockExecuteAndRelease still returns an error when the lock is held. https://github.com/grafana/grafana/pull/130630

## Lessons
- Build the run's identity from the scheduled time and let the database refuse duplicates. Kubernetes and Airflow both keep this even with leader election or row locks.
- Treat "already exists" as success and repair the schedule. Kubernetes and Airflow both had bugs where a correct duplicate check delayed or stopped later runs.
- Do not shorten the run key with a weak hash. The Kubernetes authors reported collisions after about 20 runs.
- Write down the rule for missed and overlapping runs. A fixed limit of 100 missed times could block an early Kubernetes CronJob.
- Know which promise you need. Once per interval, one at a time, and once per scheduled time are different, as Grafana found.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/scheduled-jobs-across-servers/
