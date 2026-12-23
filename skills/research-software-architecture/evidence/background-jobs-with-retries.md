# Run background jobs with retries

Move slow or unreliable work out of the request and run it in worker processes. A job must survive a worker crash, retry temporary failures, and stop visibly when it can never succeed.

## In short

**Usual way:** Most teams use the job library of their framework, such as Solid Queue, Sidekiq, Celery or Laravel queues, and do not write their own queue. The store is the existing database or Redis. We are sure about using a library, and the defaults of Rails and Laravel now use a database. Check the retry setting, because Rails with Solid Queue and Laravel do not repeat a failed job unless you ask for it, and make jobs safe to repeat. You need a separate broker when the measured load is too high or several services share jobs.

**Simpler option:** Use the established job library of your language or framework, such as Sidekiq, Celery, Laravel queues or Hangfire. It already claims, repeats and sets aside jobs. Your part is that a job may run twice without harm. Prefer one that can store jobs in your database if losing a job between saving and queueing matters. Only if none fits, build it yourself: Use one jobs table in the database you already have, with status, attempts, run_after and claimed_until columns. Insert the job in the same transaction as the business change. Workers claim rows with SELECT ... FOR UPDATE SKIP LOCKED. Finish a row only if its attempt number still matches. Better still, use an established job library for your language that does this. Add a broker only when the table is a measured bottleneck.

**Too much when:** The caller needs the result in the same response. Do the work inline with a timeout. Losing a run is harmless, such as warming a cache. An in-process task is enough.

**Traps:**
- **A job reported as accepted is not lost when a process dies.** Without task-queues the job lives only in process memory. A deploy or crash removes it, and the user waits for an email or export that never arrives, with no error anywhere. If the queue is outside the business database, leaving out outbox does the same when a crash falls between the two writes.
- **A job claimed by a dead worker becomes available again after a bounded time.** Without heartbeat-lease, the job stays marked as running forever. The user sees "processing" that never ends, and someone must edit the database by hand.
- **Running the same job twice has the same visible effect as running it once.** Without idempotent-operations, a worker that dies after charging a card but before marking the job done causes a second charge. A lease that ends while a slow worker is still running does the same.
- **A temporary failure does not lose the job or flood the failing service.** Without retry, a ten-second outage fails every job in that window and users must start again. With retry but no delay, all workers hammer the service just as it recovers.

**Try first:** Start a job, send SIGKILL to its worker after the side effect but before the job is marked done, and keep a second worker running. Expect: The second worker takes the job after the lease ends, and the side effect is visible only once.

**Sources:**
- Rails Guides, Active Job, Solid Queue: "Solid Queue is already configured for production by default." https://guides.rubyonrails.org/active_job_basics.html
- Richard Schneeman, who runs CodeTriage, a small service for open-source helpers, 2017: The email provider refused mails because a limit was reached. The job library kept repeating the job, and each run added more items before the sending failed. When the limit was raised, people got huge emails. One user reported 473 items in one mail. https://schneems.com/2017/08/15/sending-massive-emails-considered-harmful/
- wikimedia/mediawiki: The claim is a conditional update that also counts the attempt. If no row changed, another runner won and this one looks for a different job. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/JobQueue/JobQueueDB.php#L414-L433
- getsentry/taskbroker: Workers claim different rows without waiting for each other. When a worker asks for work, the claim sets a processing deadline and, if the job uses heartbeats, a heartbeat deadline. https://github.com/getsentry/taskbroker/blob/14c073300a9d/src/store/adapters/postgres.rs#L600-L630

## Fits when
- A request triggers work that is slow or calls something unreliable, such as email, exports, webhooks or media processing.
- The work must finish even if the process that accepted it dies.
- Some failures are temporary, and running the job again later is safe or can be made safe.

## Too much when
- The caller needs the result in the same response. Do the work inline with a timeout.
- Losing a run is harmless, such as warming a cache. An in-process task is enough.
- The work has many dependent steps with waits between them. Use the long-running-workflow-that-survives-crashes composition.

## Simpler option
Use the established job library of your language or framework, such as Sidekiq, Celery, Laravel queues or Hangfire. It already claims, repeats and sets aside jobs. Your part is that a job may run twice without harm. Prefer one that can store jobs in your database if losing a job between saving and queueing matters. Only if none fits, build it yourself: Use one jobs table in the database you already have, with status, attempts, run_after and claimed_until columns. Insert the job in the same transaction as the business change. Workers claim rows with SELECT ... FOR UPDATE SKIP LOCKED. Finish a row only if its attempt number still matches. Better still, use an established job library for your language that does this. Add a broker only when the table is a measured bottleneck.

## What most teams do
Most teams use the job library of their framework, such as Solid Queue, Sidekiq, Celery or Laravel queues, and do not write their own queue. The store is the existing database or Redis. We are sure about using a library, and the defaults of Rails and Laravel now use a database. Check the retry setting, because Rails with Solid Queue and Laravel do not repeat a failed job unless you ask for it, and make jobs safe to repeat. You need a separate broker when the measured load is too high or several services share jobs.

**The examples below:** Neither example is what an ordinary team should build. MediaWiki wrote its own database queue long ago, and Taskbroker serves Sentry's very high load through Kafka.
- Rails Guides, Active Job, Solid Queue (official docs): "Solid Queue is already configured for production by default." New Rails applications run jobs with a ready library that stores them in a database. https://guides.rubyonrails.org/active_job_basics.html
- Laravel documentation, queues (official docs): "In new Laravel applications, the database connection is defined as the default queue." Laravel also starts with a database queue, not with a separate broker. https://laravel.com/docs/12.x/queues
- Laravel documentation, maximum job attempts (official docs): "By default, Laravel will only attempt a job once." Retries are not automatic everywhere, so a team has to set them. https://laravel.com/docs/12.x/queues

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Richard Schneeman, who runs CodeTriage, a small service for open-source helpers, 2017:** The email provider refused mails because a limit was reached. The job library kept repeating the job, and each run added more items before the sending failed. When the limit was raised, people got huge emails. One user reported 473 items in one mail. "Every time the job ran, new issues were being assigned even though they weren’t being delivered" **For you:** Ask what a job leaves behind when it fails halfway, and what ten repeats would do. Put the outside call into its own small job, and set a highest size for what a job may send. https://schneems.com/2017/08/15/sending-massive-emails-considered-harmful/
- **Prequel, a small company that copies data between customers' databases, with thousands of jobs a day, 2023:** Some jobs waited for hours behind a long job, although other workers were free. The team could not switch off this behaviour and moved to one table in its Postgres database. The change took half a day and removed 580 lines. "each RabbitMQ consumer was prefetching the next message (job) when it picked up the current one" **For you:** With jobs of very different length, check how many jobs a worker reserves in advance. A table in your own database is enough for thousands of jobs a day. https://www.prequel.co/blog/sql-maxis-why-we-ditched-rabbitmq-and-replaced-it-with-a-postgres-queue/
- **Brandur Leach, a developer, about a problem his team first saw in production, 2015:** He describes an alarm for a queue of 10,000 jobs, although the workers were healthy. Another team had left a long transaction open on a copy of the database. Finished jobs could then not be cleaned from the table, and taking a new job became slower and slower. "monitor long-lived transactions within Postgres clusters and don’t share databases across component or team boundaries" **For you:** If your queue is a database table, raise an alarm for old open transactions, also on read copies, and give them a time limit. https://brandur.org/postgres-queues

## Patterns in it
- [Task Queues](patterns/task-queues.md): Stores each job durably before the request reports success, and hands it to a worker later.
- [Heartbeat and Lease](patterns/heartbeat-lease.md): Makes a worker's claim on a job expire, so a job held by a dead worker returns to the queue. The heartbeat part is needed only when jobs can outlast a short lease.
- [Retry](patterns/retry.md): Runs a failed job again after a growing, randomised delay, up to a fixed number of attempts.
- [Idempotent Operations](patterns/idempotent-operations.md): Makes a second or overlapping run of the same job harmless, using a key that stays the same across all attempts.
- [Dead Letter Queue](patterns/dead-letter-queue.md): Keeps jobs that ran out of attempts, with the last error, so a person can inspect and replay them. A final "dead" status in the jobs table also does this.
- [Outbox Pattern](patterns/outbox.md) (optional): Saves the job with the business change, then forwards it. Required when the queue is outside the business database and the job must not be lost after the change is saved.
- [Fencing Token](patterns/fencing-token.md) (optional): Lets other systems reject writes from an older attempt. Needed when the job's effects cannot be made safe to repeat with a key.
- [Graceful Shutdown](patterns/graceful-shutdown.md) (optional): Stops claiming on deploy and finishes or releases current jobs, so they need not wait for the lease to end.
- [Competing Consumers](patterns/competing-consumers.md): Lets several workers take different jobs from one queue at the same time. The claim is atomic, so one job goes to one worker.
- [Timeout](patterns/timeout.md): Limits the total run time of one attempt. Heartbeats alone do not stop a job that hangs while its process is alive.
- [At-Least-Once Delivery](patterns/at-least-once-delivery.md): A job stays in the queue until a worker reports success, so a crash causes a repeat and not a loss.

## Related pages
- [Import a large file from a user in the background and report the bad rows](import-a-large-file-from-a-user.md)
- [Accept webhooks from another company without losing, faking or repeating them](receive-webhooks-safely.md)
- [Run a long workflow that survives crashes](long-running-workflow-that-survives-crashes.md)
- [Take a payment or order and reliably tell other services](pay-and-notify.md)

## How it fits together
Our summary, not evidence.
1. Save the job with a stable idempotency key, in the same transaction as the business change. If the queue is a separate system, save an outbox row instead and forward it. If the jobs are in a PostgreSQL table, keep other transactions in that database short: a long one stops the clean-up of finished jobs, and fetching the next job becomes slow.
2. Keep the saved job data readable for older and newer code. During a deploy, old workers get new jobs, and new workers get old ones.
3. A worker claims one job atomically. The claim sets an expiry time and adds one to the attempt count.
4. The worker runs the job. If the job can outlast the lease, the worker sends heartbeats that extend it. Set a limit for the whole attempt as well, because a job that hangs can still send heartbeats.
5. On success, mark the job done only after its effects are saved.
6. Every heartbeat, success and failure report names the attempt number. The queue ignores a report from an attempt that no longer holds the job.
7. On a temporary failure, release the job with a later run time. On a permanent failure, skip the remaining attempts.
8. A sweeper regularly finds expired claims and returns them to the queue. Expired claims count towards a limit too.
9. When attempts run out, move the job and its last error to the dead letter queue and raise an alert.
10. After fixing the cause, replay the dead job with the same idempotency key.

## What must stay true
- **A job reported as accepted is not lost when a process dies.** Without task-queues the job lives only in process memory. A deploy or crash removes it, and the user waits for an email or export that never arrives, with no error anywhere. If the queue is outside the business database, leaving out outbox does the same when a crash falls between the two writes.
- **A job claimed by a dead worker becomes available again after a bounded time.** Without heartbeat-lease, the job stays marked as running forever. The user sees "processing" that never ends, and someone must edit the database by hand.
- **Running the same job twice has the same visible effect as running it once.** Without idempotent-operations, a worker that dies after charging a card but before marking the job done causes a second charge. A lease that ends while a slow worker is still running does the same.
- **A temporary failure does not lose the job or flood the failing service.** Without retry, a ten-second outage fails every job in that window and users must start again. With retry but no delay, all workers hammer the service just as it recovers.
- **A job that can never succeed stops, and stays visible.** Without dead-letter-queue, a bad job either loops forever and takes worker time from others, or is deleted. The user's work is missing and nobody can say why.

## Tests worth having
- **Kill the worker in the middle of a job:** Start a job, send SIGKILL to its worker after the side effect but before the job is marked done, and keep a second worker running. Expect: The second worker takes the job after the lease ends, and the side effect is visible only once.
- **Job outlasts its lease:** Make a job sleep for longer than the lease, once with heartbeats and once without. Expect: With heartbeats only one worker runs it. Without them it may start twice, but the result is the same as one run.
- **Late report from an old attempt:** Pause a worker until its lease ends and a second worker takes the job, then let the first report a failure. Expect: The report is ignored. The second attempt keeps the job and no attempt is used up.
- **Many workers, one job:** Start 20 workers at once against a queue with one job. Expect: Exactly one worker claims it and the attempt count is 1.
- **Poison job:** Enqueue a job that always crashes the worker process, followed by 100 normal jobs. Expect: The bad job reaches the dead letter queue after the attempt limit, and all 100 normal jobs finish.
- **Dependency outage:** Block the external service for one minute while 1000 jobs are queued, then restore it. Expect: Retries spread out over time, the service is not hit by all jobs at once, and every job completes.
- **Dead letter store is down:** Make writes to the dead letter queue fail while a job runs out of attempts. Expect: The job stays in the main store, or is dropped with an alert if you chose that. It never vanishes silently.

## wikimedia/mediawiki
MediaWiki, the wiki software behind Wikipedia. The code is its default, database-backed job queue. Wikimedia also maintains a separate event-based queue (JobQueueEventBus in the EventBus extension), so this code does not show how Wikipedia itself runs jobs. GitHub holds a mirror. Development happens on Wikimedia Gerrit. License: GPL-2.0-or-later.

**Limits of this example:** There is no heartbeat, so a job that runs longer than the claim time can run twice. Success deletes the row by id without checking who holds the claim. A failed job stays claimed and waits for the claim to expire, so the retry delay is a fixed time and does not grow. There is no separate dead letter queue. Jobs out of attempts stay in the table and are deleted after a retention period (seven days), without a stored error. The default configuration sets a claim time of one hour. A queue configured without one never recycles claimed jobs.

**Code and documents:**
- The claim is a conditional update that also counts the attempt. If no row changed, another runner won and this one looks for a different job. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/JobQueue/JobQueueDB.php#L414-L433
- The sweeper takes a named lock, finds expired claims with attempts left, and clears the claim. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/JobQueue/JobQueueDB.php#L699-L744
- Old jobs that used all attempts are deleted and counted as abandoned. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/JobQueue/JobQueueDB.php#L746-L773
- The runner acknowledges only after the job ran, and leaves a failed retryable job claimed. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/JobQueue/JobRunner.php#L229-L234

**What the authors wrote** (the part after the quote is our reading):
- 2012-11-01 (commit): "This can handle torture testing with dozens of processes using NullJob without deadlocks." The authors changed the claim step because of deadlocks, and tested it with many competing processes doing no real work. https://github.com/wikimedia/mediawiki/commit/c4924bb8bb97
- 2012-11-14 (commit): "This adds a new 'claimTTL' setting which recycles jobs into the queue if they have been claimed for longer than that duration" The title says this is for runners that die. Our interpretation is that until then a claimed job was not run again. The expiry and the attempt counter came in the same change. https://github.com/wikimedia/mediawiki/commit/cd000590ee69
- 2012-12-06 (commit): "Also use GET_LOCK() to assure that two processes are not doing this update at the same time." The new sweeper could cause deadlocks of its own, which the authors call modest in frequency. They limited it to one at a time and deleted rows by primary key. https://github.com/wikimedia/mediawiki/commit/47e9cc7fe89f
- 2013-01-31 (commit): "Jobs will be re-attempted if run() returns false." Retry first covered dead runners, and now also covers jobs that report failure. Our interpretation is that one expiry mechanism was reused for both. https://github.com/wikimedia/mediawiki/commit/77ae02cebf73

## getsentry/taskbroker
Sentry's task broker. It reads jobs from Kafka, stores them, and gives them to workers over gRPC. The license is source-available and turns into Apache 2.0 later, so check it before copying code. License: FSL-1.1-ALv2.

**Limits of this example:** A status update matches on the job id only, so a late worker can overwrite a newer attempt. A retry is published under a new id before the old one is marked complete. A crash between those steps can create two retries that the insert check cannot match. A failed dead letter write is logged and the job is dropped, on purpose. Jobs out of attempts are discarded unless the job asks for dead lettering. The broker applies the retry delay it is given and adds no growth or random variation of its own.

**Code and documents:**
- Workers claim different rows without waiting for each other. When a worker asks for work, the claim sets a processing deadline and, if the job uses heartbeats, a heartbeat deadline. When the broker pushes work, it sets a short claim expiry first. https://github.com/getsentry/taskbroker/blob/14c073300a9d/src/store/adapters/postgres.rs#L600-L630
- Expired jobs go back to pending and use a separate counter. At-most-once jobs go to failure instead. https://github.com/getsentry/taskbroker/blob/14c073300a9d/src/store/adapters/postgres.rs#L1214-L1270
- The separate counter has its own limit, so a job that keeps killing workers also stops. https://github.com/getsentry/taskbroker/blob/14c073300a9d/src/store/adapters/postgres.rs#L1282-L1307
- A retry is published first, and the old job is marked complete only if that worked. This prefers a duplicate over a loss. https://github.com/getsentry/taskbroker/blob/14c073300a9d/src/upkeep.rs#L152-L193
- Dead letter publishing. A failed publish is logged with the message, and the job is still marked complete. https://github.com/getsentry/taskbroker/blob/14c073300a9d/src/upkeep.rs#L244-L282

**What the authors wrote** (the part after the quote is our reading):
- 2024-11-26 (commit): "If we manage to get a replayed message we don't want to crash the consumer." Early on the authors accepted that Kafka can deliver a message again. The insert now ignores an id that is already stored. https://github.com/getsentry/taskbroker/commit/70f30d1b3ece
- 2025-05-05 (pull request, merged): "instead of holding on to it indefinitely log the message out and discard the message" The authors chose to drop a job rather than let it block the store when the dead letter queue refuses it. This is a trade-off, not a general rule. https://github.com/getsentry/taskbroker/pull/344
- 2026-04-02 (pull request, merged): "This isn't good because it eats through processing attempts, resulting in needlessly dropped tasks." A failed push was noticed only when the processing deadline passed, the same as a worker that died. The authors added a separate state (named Claimed in the code) so delivery problems do not use up attempts. https://github.com/getsentry/taskbroker/pull/586
- 2026-11-05 (pull request, merged): "Update the upkeep flow to also catch and retry activations with a heartbeat deadline that has expired." One processing deadline per job was not enough. Our interpretation is that heartbeats let long jobs keep a long deadline while dead workers are found sooner. https://github.com/getsentry/taskbroker/pull/847
- 2026-11-09 (pull request, merged, comment): "the broker can't tell the difference between a missed heartbeat and a worker being gone" The author confirms that a late result from the first worker can overwrite the row of the retry, and calls this a deliberate choice for running each job at least once. Short heartbeats make it more likely. https://github.com/getsentry/taskbroker/pull/847#issuecomment-6751380716

## Lessons
- Put an expiry on every claim from the start. MediaWiki had to add it later for runners that die, and Taskbroker now uses three kinds of deadline.
- Count worker deaths separately from job failures, and limit both. Taskbroker needs this because a missed deadline does not show who was at fault.
- Test the claim and the sweeper with many processes. MediaWiki had to reduce deadlocks in both.
- Order the writes so that a crash creates a duplicate, not a loss. Then make jobs idempotent with your own key, because a queue's retry may carry a new id.
- Decide what happens when the dead letter queue itself fails. Taskbroker first held such jobs, then chose to log and drop them.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/background-jobs-with-retries/
