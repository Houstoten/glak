# Run a long workflow that survives crashes

Run a process of several steps that takes minutes to months, with waits, retries and calls to other systems. After any crash or deploy it continues from the last saved step, and a finished step is not decided again.

## In short

**Usual way:** Most teams keep a status column on the order or request and let background jobs move it to the next step. That is our judgement; we found no survey. Frameworks now add small helpers for jobs with several steps, and clouds offer ready workflow services. You need a workflow engine when you have many kinds of workflows, waits of days, or branches that nobody can follow in the status column. Use an existing engine and do not write one.

**Simpler option:** Keep one row per workflow with a state, a version and a next_action_at time. A background job loads the row, does one step, and saves the new state only if the version has not changed. The next_action_at time wakes the workflow again, so no separate queue is needed. Two servers may still run the same step, so give every outside call a key made of workflow id and step. This is enough for a fixed list of steps. When you need branches, parallel steps or many workflow types, use an existing engine instead of building one.

**Too much when:** The work is one step. Use the background-jobs-with-retries composition. The whole process takes seconds and can safely start again from the beginning.

**Traps:**
- **After a crash, the workflow continues from its last saved step.** Without durable-execution, progress lives in process memory. After a deploy the order starts again from step one, or disappears while the customer still sees "in progress".
- **A workflow that is not finished always has something saved that will wake it.** Without outbox, a crash after saving the state but before queuing the next task leaves a healthy-looking workflow that never moves. The user waits forever and no error is logged. Where the two cannot be saved together, a reconciliation-loop must find and repair such workflows.
- **A step whose worker dies or hangs is noticed within a known time.** Without timeout, the workflow waits for a result that nobody will send. The user sees the same step "in progress" for days.
- **Only one decision is accepted for each version of a workflow.** Without optimistic-concurrency-control, two servers load the same state and both save. One result is overwritten, or two branches start, and the customer gets two shipments.

**Try first:** For one workflow, repeat the run and kill the server before the save, after the save but before sending tasks, and after sending tasks. Expect: Every run ends in the same final state, and each external effect is visible once.

**Sources:**
- Rails Guides, job continuations: "When using continuations, the job automatically resumes from the last completed step, instead of restarting from the beginning." https://guides.rubyonrails.org/active_job_basics.html
- Nango, a product for connecting applications to outside APIs, 2024: Nango used the workflow engine Temporal from the first day, but could not use its main feature, which is to continue a failed workflow. It built a queue and a scheduler on its own PostgreSQL database and moved all accounts in about a week, after running both side by side. One slow query blocked the queue until they stored a link to the previous run. https://nango.dev/blog/migrating-from-temporal-to-a-postgres-based-task-orchestrator
- cadence-workflow/cadence: State, next tasks and the ownership check go into one batch, so they are all saved or all refused. https://github.com/cadence-workflow/cadence/blob/e0181ba0dbad/common/persistence/nosql/nosqlplugin/cassandra/workflow.go#L158-L201
- conductor-oss/conductor: Deciding happens under a lock. If the lock is taken, the workflow is queued again soon so that the wake-up is not lost. https://github.com/conductor-oss/conductor/blob/7619a7da4b06/core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutorOps.java#L1805-L1837
- Azure/durabletask: Saved events are replayed first to rebuild the position. Then the new events are applied. https://github.com/Azure/durabletask/blob/bfc84da287e8/src/DurableTask.Core/TaskOrchestrationExecutor.cs#L150-L174

## Fits when
- The process has several steps with side effects, and stopping halfway leaves something wrong, such as an order that is paid but not shipped.
- It waits for long periods for timers, people or other systems.
- Servers are replaced while workflows are running.
- People need to see which step a given workflow has reached.

## Too much when
- The work is one step. Use the background-jobs-with-retries composition.
- The whole process takes seconds and can safely start again from the beginning.
- All steps change one database. Use one transaction.

## Simpler option
Keep one row per workflow with a state, a version and a next_action_at time. A background job loads the row, does one step, and saves the new state only if the version has not changed. The next_action_at time wakes the workflow again, so no separate queue is needed. Two servers may still run the same step, so give every outside call a key made of workflow id and step. This is enough for a fixed list of steps. When you need branches, parallel steps or many workflow types, use an existing engine instead of building one.

## What most teams do
Most teams keep a status column on the order or request and let background jobs move it to the next step. That is our judgement; we found no survey. Frameworks now add small helpers for jobs with several steps, and clouds offer ready workflow services. You need a workflow engine when you have many kinds of workflows, waits of days, or branches that nobody can follow in the status column. Use an existing engine and do not write one.

**The examples below:** None of the examples shows the usual status column. Cadence, Conductor and Durable Task are the engines themselves, so their code explains what an engine guarantees, not what an application should contain.
- Rails Guides, job continuations (official docs): "When using continuations, the job automatically resumes from the last completed step, instead of restarting from the beginning." A common framework now offers saved steps inside a normal background job, without a separate engine. https://guides.rubyonrails.org/active_job_basics.html
- AWS Step Functions Developer Guide (official docs): "Standard workflows are ideal for long-running, auditable workflows, as they show execution history and visual debugging." Clouds sell the engine as a ready service, so a team seldom needs to build it. https://docs.aws.amazon.com/step-functions/latest/dg/welcome.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Nango, a product for connecting applications to outside APIs, 2024:** Nango used the workflow engine Temporal from the first day, but could not use its main feature, which is to continue a failed workflow. It built a queue and a scheduler on its own PostgreSQL database and moved all accounts in about a week, after running both side by side. One slow query blocked the queue until they stored a link to the previous run. "This reduced Temporal, an otherwise really impressive and interesting product, to a pretty expensive and complex queuing and scheduling system for us." **For you:** Check that you really need to continue in the middle of a process. If each task can start again, a table in your database is enough. https://nango.dev/blog/migrating-from-temporal-to-a-postgres-based-task-orchestrator
- **Armin Ronacher, who wrote the web framework Flask, about a small workflow tool built at his company Earendil, 2026:** The company built its own saved steps on PostgreSQL and used them for five months, mostly for AI agents. The basic design stayed the same. The list in the quote is what they had to add once real work ran on it. Deleting old data is still not solved well. "hardened claim handling, watchdogs that terminate broken workers, deadlock prevention, proper lease management, event race conditions" **For you:** Saved steps in PostgreSQL work in production, but the difficult part is everything around them, so use an existing library before you write your own. https://lucumr.pocoo.org/2026/4/4/absurd-in-production/
- **Quo, a phone service for companies, 2026:** Quo found the hosted Temporal service too expensive at its volume and runs the engine itself on PostgreSQL. When the workflows grew, one database could not take all the writes, so it split the engine in two and then began a move to Cassandra. The move was not finished when they wrote this. "With self-hosting, you trade a financial burden for an operational one." **For you:** An engine that you run yourself is another database to look after. For a small team the hosted service or a table in your own database is usually less work. https://www.quo.com/blog/postgres-to-cassandra/

## Patterns in it
- [Durable Execution](patterns/durable-execution.md) (optional): Saves every step result and rebuilds the workflow's position from saved data after a crash. Use an existing engine for this, such as Temporal, which began as a fork of Cadence. For a short fixed list of steps, a status column and a job are enough.
- [Outbox Pattern](patterns/outbox.md): Saves the new state and the next tasks or timers together, so a crash cannot leave one without the other.
- [Optimistic Concurrency Control](patterns/optimistic-concurrency-control.md): Saves progress only if the workflow has not changed since it was loaded, so two servers cannot both advance it.
- [Idempotent Operations](patterns/idempotent-operations.md): Makes repeated steps and repeated completion messages harmless, using a key per workflow and step.
- [Retry](patterns/retry.md): Runs a failed or timed-out step again after a saved delay, up to a limit.
- [Timeout](patterns/timeout.md): Saves a deadline with every step sent to a worker, so a step whose worker died or hangs is noticed.
- [Heartbeat and Lease](patterns/heartbeat-lease.md) (optional): Gives one server temporary ownership of a workflow or a group of workflows, which reduces conflicts and is needed for cached state. Heartbeats from a long step also show a dead worker before the step's full timeout.
- [Fencing Token](patterns/fencing-token.md) (optional): Adds a growing ownership number to every write. Required once a server owns a group of workflows and keeps their state in memory.
- [Reconciliation Loop](patterns/reconciliation-loop.md) (optional): Regularly finds workflows with no pending task or timer and queues them again. Required if state and queue cannot be saved together.
- [Event Sourcing](patterns/event-sourcing.md) (optional): Stores progress as an ordered list of events, which allows replay and gives a full history.
- [Saga](patterns/saga.md) (optional): Defines steps that undo earlier ones when a later step fails for good.
- [Distributed Lock](patterns/distributed-lock.md) (optional): Lets one server at a time decide about a workflow, to save work. Conductor uses it. It can expire too early, so the save must still be conditional.

## Related pages
- [Know when an item that passes through several services is finished](know-when-an-item-is-finished-across-services.md)
- [Run background jobs with retries](background-jobs-with-retries.md)
- [Make a request safe to repeat](make-a-request-safe-to-repeat.md)
- [Take a payment or order and reliably tell other services](pay-and-notify.md)

## How it fits together
Our summary, not evidence.
1. Save the new workflow with a unique id chosen by the caller, together with its first task. Starting it again with that id returns the existing workflow.
2. A server loads the workflow and its version, and rebuilds the position from saved state or by replaying events.
3. It decides the next steps without calling outside systems. Time, random values and external results come from saved data.
4. It saves the new state, the next tasks, and the timers together, including a deadline for each task, on condition that the version is unchanged. On a conflict it discards the decision and reloads.
5. Only after the save are tasks sent to workers.
6. A worker runs the step with a key made of workflow id and step id, and reports the result with its attempt number.
7. The server accepts the first final result for that step and ignores late or repeated ones. It then decides again.
8. Timers are saved rows. When one is due, it wakes the workflow for a timeout, a retry or a wait that ended.
9. If a save times out, treat the result as unknown and read again before deciding. The slow save can still land after that read, so every later save must also check the version.
10. Before you deploy changed workflow code, decide what happens to workflows that are already running. Let them finish with the old steps, for example by saving a code version with each workflow.

## What must stay true
- **After a crash, the workflow continues from its last saved step.** Without durable-execution, progress lives in process memory. After a deploy the order starts again from step one, or disappears while the customer still sees "in progress".
- **A workflow that is not finished always has something saved that will wake it.** Without outbox, a crash after saving the state but before queuing the next task leaves a healthy-looking workflow that never moves. The user waits forever and no error is logged. Where the two cannot be saved together, a reconciliation-loop must find and repair such workflows.
- **A step whose worker dies or hangs is noticed within a known time.** Without timeout, the workflow waits for a result that nobody will send. The user sees the same step "in progress" for days.
- **Only one decision is accepted for each version of a workflow.** Without optimistic-concurrency-control, two servers load the same state and both save. One result is overwritten, or two branches start, and the customer gets two shipments.
- **A repeated step or a late result does not change the outcome.** Without idempotent-operations, a worker that charged the card and died before reporting is run again and charges twice. A late "in progress" message can also reopen a step that already finished.
- **A temporary step failure delays the workflow and does not end it.** Without retry, a short outage at a partner fails workflows that had already run for days, and someone must repair each one by hand.

## Tests worth having
- **Kill the server at every save point:** For one workflow, repeat the run and kill the server before the save, after the save but before sending tasks, and after sending tasks. Expect: Every run ends in the same final state, and each external effect is visible once.
- **Two servers advance the same workflow:** Pause a server after it loads a workflow, let another server advance it, then resume the first. Expect: The first server's save is rejected, it sends no tasks, and it reloads.
- **Save with an unknown result:** Make the database apply a save but drop its reply, so the server sees a timeout. Expect: The server reads again before deciding, and no step is lost or added twice. Repeat with the save landing after that read. The next save is then refused.
- **Late and repeated completion:** Let a step time out and be retried, then deliver the first attempt's result, and deliver the second attempt's result twice. Expect: One result is recorded for the step, and the next step starts once.
- **Restart during a long wait:** Start a workflow with a timer, stop all servers until after the timer is due, then start them. Expect: The timer fires soon after start, and it moves the workflow forward once.
- **Deploy changed workflow code:** Start a workflow, deploy a version with a step added before the current position, then let it continue. Expect: The old workflow finishes with its old steps, or stops with a clear error. It does not silently take a wrong path.

## cadence-workflow/cadence
Cadence, a workflow engine that started at Uber (formerly uber/cadence). This repository is the server. Workflow code runs in separate client SDKs. License: Apache-2.0.

**Limits of this example:** History events are saved before the state and its tasks, in a separate write. The state and tasks are saved together. Replay of workflow code is in the SDKs and cannot be seen here. A step can run more than once, so steps must be idempotent. Ownership is per shard, a group of workflows, which adds complexity that a small system does not need.

**Code and documents:**
- State, next tasks and the ownership check go into one batch, so they are all saved or all refused. https://github.com/cadence-workflow/cadence/blob/e0181ba0dbad/common/persistence/nosql/nosqlplugin/cassandra/workflow.go#L158-L201
- Three results are handled differently, namely a conflict, lost ownership, and an unknown result. The last one renews the ownership number first. https://github.com/cadence-workflow/cadence/blob/e0181ba0dbad/service/history/shard/context.go#L841-L891
- A new owner blocks the old one first and reads the state only after that. https://github.com/cadence-workflow/cadence/blob/e0181ba0dbad/service/history/shard/context.go#L1939-L1956
- A result from an older attempt is refused. This check is skipped when a step is completed by its id instead of a task token. https://github.com/cadence-workflow/cadence/blob/e0181ba0dbad/service/history/engine/engineimpl/respond_activity_task_completed.go#L91-L103

**What the authors wrote** (the part after the quote is our reading):
- 2017-02-17 (commit): "ShardContext manages the close handling and writes to shardClosedCh when it sees ShardOwnershipLostError." From early on, a server that loses ownership stops working on that shard. It learns this from a refused write. https://github.com/cadence-workflow/cadence/commit/0daa2760403f
- 2017-03-13 (issue): "This is because the write could still be applied after executing the read." The authors saw that reading again after a timeout is not enough, because the slow write may land later. https://github.com/cadence-workflow/cadence/issues/88
- 2017-04-28 (commit): "it is hard to tell all the possible error codes under which we cannot tell if write was finished." The authors stopped listing the unclear errors. They list the few errors that surely mean no write, and treat all others as unknown. https://github.com/cadence-workflow/cadence/commit/bb84f1e1a746
- 2018-04-13 (pull request, merged): "When the retry backoff timer fires, we directly generate activity task from timer queue process" Retries moved to the server as saved timers. Our interpretation is that this keeps retries working when the workflow's own worker is down. https://github.com/cadence-workflow/cadence/pull/669
- 2026-12-22 (commit): "this can lose timers: the previous owner can delete timer tasks up to the ack level it persisted" After almost ten years the takeover still had a gap. The new owner read the state before blocking the old one. The order is now reversed. The message still calls the other half of the fix a follow-up, but it was merged a few hours earlier (pull request 8938, below). https://github.com/cadence-workflow/cadence/commit/e0181ba0dbad
- 2026-12-21 (pull request, merged): "The timer range delete is not fenced by the range ID, so a host that lost a shard could delete the new owner's timers." The other half. Saves were protected by the ownership number, but deletes were not. A deleted timer never fires, so the workflow is stuck. An old owner now deletes only up to the point that it saved while it was still the owner. https://github.com/cadence-workflow/cadence/pull/8938

## conductor-oss/conductor
Conductor, a workflow engine created at Netflix and now run by its community. The original Netflix repository is archived. Workflows are data, not replayed code. License: Apache-2.0.

**Limits of this example:** State and queue messages are separate writes, and a sweeper repairs lost messages. Each workflow is protected by a lock with a time limit, and we found no fencing number in the code we read. The server's default properties use a lock that works only inside one process, so several servers need a shared lock to be configured. The "first final result wins" write is not atomic on Cassandra or on stores that use the default version, according to the pull request.

**Code and documents:**
- Deciding happens under a lock. If the lock is taken, the workflow is queued again soon so that the wake-up is not lost. https://github.com/conductor-oss/conductor/blob/7619a7da4b06/core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutorOps.java#L1805-L1837
- A long decision checks the time between rounds. Close to the end of the lock it saves its state and continues later. One very slow round could still outlast the lock. https://github.com/conductor-oss/conductor/blob/7619a7da4b06/core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutorOps.java#L1964-L1980
- A task update is saved only if the stored task has not finished. A late update is ignored. https://github.com/conductor-oss/conductor/blob/7619a7da4b06/core/src/main/java/com/netflix/conductor/core/execution/WorkflowExecutorOps.java#L1195-L1224
- For a workflow whose tasks did not change, the sweeper finds waiting tasks with no queue message, checks again, and puts them back. https://github.com/conductor-oss/conductor/blob/7619a7da4b06/core/src/main/java/org/conductoross/conductor/core/execution/WorkflowSweeper.java#L215-L256

**What the authors wrote** (the part after the quote is our reading):
- 2025-04-29 (pull request, merged): "This is due to lack of locking on some critical parts where you can have concurrent access to update a workflow." Some workflows had ended while their tasks were still marked as running. The authors first added more locking. https://github.com/conductor-oss/conductor/pull/496
- 2025-06-16 (pull request, merged): "the unreleased lock prevented subsequent task updates, effectively stalling affected workflows" That change was reverted, because locks were not released for parallel steps. More locking had replaced wrong states with stuck workflows. https://github.com/conductor-oss/conductor/pull/530
- 2026-07-10 (commit): "The lost wake-up is decide() returning null on a workflow-lock miss" Callers ignored the failed lock, so nothing woke the workflow for minutes. Queuing it again is now part of the decide step. https://github.com/conductor-oss/conductor/commit/bb5c3da2a1ac
- 2026-11-29 (pull request, merged): "Fix, lock-free: the first terminal write wins, in the store" For task results the authors chose a conditional write instead of another lock. https://github.com/conductor-oss/conductor/pull/1900
- 2026-12-02 (pull request, merged): "This comparison found the 15 decider bugs that #1846 fixes." The authors wrote a formal TLA+ specification and compared a running server with it. The specification states rules that until then existed only in the code. The pull request also lists one mismatch in 100 test runs that was not yet explained. https://github.com/conductor-oss/conductor/pull/1928

## Azure/durabletask
Microsoft's Durable Task Framework, a .NET library that replays workflow code from saved history. Azure Durable Functions builds on it. License: Apache-2.0.

**Limits of this example:** The Azure Storage version sends new messages before it saves the history, so there is no atomic outbox. Duplicates are expected and filtered out later. A TODO in the code says that a history update may be partly saved. The check for changed workflow code finds only some changes.

**Code and documents:**
- Saved events are replayed first to rebuild the position. Then the new events are applied. https://github.com/Azure/durabletask/blob/bfc84da287e8/src/DurableTask.Core/TaskOrchestrationExecutor.cs#L150-L174
- If the current code no longer schedules the step found in history, the workflow stops with a clear error. https://github.com/Azure/durabletask/blob/bfc84da287e8/src/DurableTask.Core/TaskOrchestrationContext.cs#L327-L359
- A second completion of the same step is logged and ignored. https://github.com/Azure/durabletask/blob/bfc84da287e8/src/DurableTask.Core/TaskOrchestrationContext.cs#L476-L490
- The order is to send messages, save history if the ETag still matches, then delete the input messages. A crash repeats work but does not lose it. https://github.com/Azure/durabletask/blob/bfc84da287e8/src/DurableTask.AzureStorage/AzureStorageOrchestrationService.cs#L1342-L1405

**What the authors wrote** (the part after the quote is our reading):
- 2019-10-28 (pull request, merged): "There are several race conditions in DurableTask.AzureStorage which can result in slow processing and duplicate executions." The authors described the known races, and how each is handled, in a new README. They preferred this to another proposal with a higher performance cost. https://github.com/Azure/durabletask/pull/331
- 2020-01-06 (pull request, merged): "It won't fix 100% of split-brains caused by partition movement, but it should take care of the low-hanging fruit." Checking the lease before work reduces double ownership but cannot prevent it. The authors say so openly. https://github.com/Azure/durabletask/pull/360
- 2021-09-15 (commit): "Current checks for nondeterminism are fairly limited, and only catch major control flow changes." The authors now also compare the signatures of replayed calls, and call the checks best effort. Our interpretation is that changed workflow code is a main cause of such mismatches. https://github.com/Azure/durabletask/commit/ec5b92713774
- 2025-12-09 (pull request, merged): "The only way to prevent this from happening, as far as I can tell, is to introduce etag usage for the instance table." A paused worker could mark a finished workflow as running again. History was protected by a version check, but the status table was not. The authors made the new check optional and off by default, because it needs an extra read. https://github.com/Azure/durabletask/pull/1280

## Lessons
- Use a conditional write for correctness and a lock only to save work. Conductor and Durable Task both added conditional writes later, for updates that their locks or leases did not protect.
- Save the next task with the state. If you cannot, choose the order on purpose and add repair. Durable Task prefers duplicates, and Conductor uses a sweeper.
- A database timeout means "unknown", not "failed". Cadence raises its ownership number after such an error, so that the next read can be trusted.
- When ownership moves, block the old owner before reading its state.
- Never drop a wake-up. If a server cannot take the lock, it must leave something saved that tries again.
- Everything a stale worker can write or delete needs protection, not only the main history. Durable Task missed its status table, and Cadence missed the deletion of timers.
- Do not build an engine casually. All three projects still fix races after years of use, and comparing a server with a formal specification found 15 bugs in Conductor.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/long-running-workflow-that-survives-crashes/
