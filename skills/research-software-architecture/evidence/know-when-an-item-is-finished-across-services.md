# Know when an item that passes through several services is finished

Several services handle an item, such as an order or an upload, and send each other messages. Every item must end with one clear result, and all screens and reports must agree on it.

## In short

**Usual way:** Most teams keep a status column on the item in the service that accepted it, and each step changes it. Inside one application they use the batch feature of their job library, which counts open jobs and calls a function at the end. That is our judgement; we found no survey. Between services, simple flows run on messages without a controller. You need more when items stay "in progress" and nobody can say which step is missing.

**Simpler option:** Keep one table in one service, with a row per item and a row per expected step, created before any work is sent. Services report to this owner, and only the owner sets the final state. A scheduled query closes or reports overdue steps. If all steps are jobs of one application, first use the batch feature of your job library, such as Laravel's batches or Celery's chord.

**Too much when:** One worker does all steps in order. Use background-jobs-with-retries. Nobody waits for the end.

**Traps:**
- **Every accepted item becomes final within a known time.** Without timeout and reconciliation-loop, one lost message leaves it "in progress" forever, with no error in the logs.
- **An item is done only when every essential step on its saved list has a result.** Without the saved list of fan-out-fan-in, a fast step ends before the others are registered, and the item is done too early.
- **One result per step counts.** Without idempotent-operations, a repeat lowers a counter twice, and the item is done while a step still runs.
- **A final state changes only through a visible new run or correction.** Without finite-state-machine, a late result turns "failed" into "done" after the customer was told.

**Try first:** Drop the result of one step. Expect: After its deadline the item is repaired or becomes final, and the step is named.

**Sources:**
- Laravel documentation, job batching: "execute a group of jobs in parallel and then perform some action when the batch of jobs has completed executing" https://laravel.com/docs/12.x/queues
- Cloudflare, a large network and security company, 2023: Workers were connected to the message system and reported as healthy, but sat idle until somebody restarted them. Cloudflare changed the health check to ask whether the reading position moves while messages are waiting. The first version made healthy workers restart one after another, because it remembered positions of partitions that had moved to another worker. https://blog.cloudflare.com/intelligent-automatic-restarts-for-unhealthy-kafka-consumers/
- DependencyTrack/hyades-apiserver: All five expected steps of an upload are saved in one transaction, each with the step before it. https://github.com/DependencyTrack/hyades-apiserver/blob/df5302fb0b75/apiserver/src/main/java/org/dependencytrack/persistence/WorkflowStateQueryManager.java#L248-L290
- Chocobozzz/PeerTube: One statement lowers the counter and returns it, so parallel jobs do not overwrite each other. It stops at zero, which hides extra reports. https://github.com/Chocobozzz/PeerTube/blob/0f75cdc2c9a5/server/core/models/video/video-job-info.ts#L95-L118
- goharbor/harbor: A task accepts only a later status of the same run, or a newer run. Late and repeated reports change nothing. https://github.com/goharbor/harbor/blob/0bf149812295/src/pkg/task/dao/task.go#L216-L235

## Fits when
- Several services do a part each, some in parallel, and somebody waits for the whole.
- Items stay "in progress", or two screens show different states or totals.

## Too much when
- One worker does all steps in order. Use background-jobs-with-retries.
- Nobody waits for the end.

## Simpler option
Keep one table in one service, with a row per item and a row per expected step, created before any work is sent. Services report to this owner, and only the owner sets the final state. A scheduled query closes or reports overdue steps. If all steps are jobs of one application, first use the batch feature of your job library, such as Laravel's batches or Celery's chord.

## What most teams do
Most teams keep a status column on the item in the service that accepted it, and each step changes it. Inside one application they use the batch feature of their job library, which counts open jobs and calls a function at the end. That is our judgement; we found no survey. Between services, simple flows run on messages without a controller. You need more when items stay "in progress" and nobody can say which step is missing.

**The examples below:** PeerTube is closest to the usual way, with a state on the video and a counter of open jobs. Harbor and Dependency-Track can run thousands of tasks for one item or many items at once, and Dependency-Track wrote its own workflow engine, which is unusual.
- Laravel documentation, job batching (official docs): "execute a group of jobs in parallel and then perform some action when the batch of jobs has completed executing" A widely used framework has the join of parallel jobs built in, with a table for the state of each batch. https://laravel.com/docs/12.x/queues
- AWS Prescriptive Guidance, saga choreography pattern (official docs): "when there are only a few participants in the saga, and you need a simple implementation with no single point of failure" Messages without a controller are advised for few services. The same page says that timeouts and retries are harder to add this way. https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/saga-choreography.html
- Enterprise Integration Patterns, Aggregator (guide): "if not all items are received within a certain time-out period an error condition should be raised" The common description of joining messages already asks for a rule for completeness and a time limit. https://www.enterpriseintegrationpatterns.com/patterns/messaging/Aggregator.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Cloudflare, a large network and security company, 2023:** Workers were connected to the message system and reported as healthy, but sat idle until somebody restarted them. Cloudflare changed the health check to ask whether the reading position moves while messages are waiting. The first version made healthy workers restart one after another, because it remembered positions of partitions that had moved to another worker. "it does not mean the consumer is actively processing messages" **For you:** Check progress, not only the connection. Begin with an alert, and restart automatically only after you have tested what happens when work moves between workers. https://blog.cloudflare.com/intelligent-automatic-restarts-for-unhealthy-kafka-consumers/
- **Datadog, a large monitoring company, 2026:** Data passes through hundreds of services on many different routes. Datadog gives each payload an id, records when it enters and leaves each part of the route, and ignores repeats. Payloads are grouped by the time at which they first arrived. With parallel branches, waiting for the slowest one made data look incomplete that was already usable, so they changed how branches are combined. "each segment is measured independently by comparing how many payloads enter it with how many exit it" **For you:** Compare what went in with what came out for each step and each period of arrival, by id. A small team can do this with one query and does not need the special system or the sampling. The author sells something here: Monitoring products. The system in the article is internal. https://www.datadoghq.com/blog/engineering/data-pipeline-completeness/
- **Martin Fowler, author and consultant at Thoughtworks, about systems that he and his colleagues saw, 2017:** He describes systems in which services only announce events. They are easy to connect, but a process that runs across many events is written down nowhere, which makes it hard to debug and change. "often the only way to figure out this flow is from monitoring a live system" **For you:** If a business process runs over your events, write its steps down in one place, even if no central service controls them. https://martinfowler.com/articles/201701-event-driven.html

Not found: We found no report by a small company with numbers on stuck items before and after a fix, and none about returning from a workflow engine to plain messages for this reason. The page long-running-workflow-that-survives-crashes has a report about leaving an engine.

## Patterns in it
- [Finite State Machine](patterns/finite-state-machine.md): Lists the states, says which are final, and allows only valid changes.
- [Fan-Out / Fan-In](patterns/fan-out-fan-in.md): Starts parallel steps and joins their results against a saved list.
- [Idempotent Operations](patterns/idempotent-operations.md): Keeps one result per item, run and step, so repeats change nothing.
- [Optimistic Concurrency Control](patterns/optimistic-concurrency-control.md): Lets one writer close the item. A row lock is an equal substitute.
- [Timeout](patterns/timeout.md): Gives each step a saved deadline.
- [Reconciliation Loop](patterns/reconciliation-loop.md): Regularly finds and closes or repairs overdue items.
- [Correlation ID Propagation](patterns/correlation-id-propagation.md): Carries the item id and run id in every message and log line.
- [Outbox Pattern](patterns/outbox.md) (optional): Saves a result and its message together. Without it, the regular check must send lost messages again.
- [Reconciliation](patterns/reconciliation.md) (optional): Compares two places by item id. Needed when a second place keeps a copy.
- [Dead Letter Queue](patterns/dead-letter-queue.md) (optional): Holds messages that keep failing. The owner must be told too.
- [Health Check](patterns/health-check.md) (optional): Shows whether a worker makes progress, not only that it runs.
- [Choreography](patterns/choreography.md) (optional): Services react to each other's messages. One owner still decides the end.
- [Durable Execution](patterns/durable-execution.md) (optional): A workflow engine starts the steps and waits for them. See long-running-workflow-that-survives-crashes.

## Related pages
- [Take a payment or order and reliably tell other services](pay-and-notify.md)
- [Run a long workflow that survives crashes](long-running-workflow-that-survives-crashes.md)
- [Generate and deliver scheduled reports written by an LLM](write-scheduled-reports-with-an-llm.md)
- [Delete everything about a user or customer, in every store, and be able to show it](delete-a-users-data-completely.md)

## How it fits together
Our summary, not evidence.
1. Choose one owner, usually the service that accepted the item. Others report only their own step.
2. Name the final states, for example done, done with missing parts, failed, cancelled. Decide which steps are essential.
3. Define the routes in one place in the code. When an item arrives, save its expected steps with a run id and deadlines before sending work. Save a step that does not apply as skipped.
4. If the number of parts is known only later, keep the splitting step open until all parts are saved. An item with no parts must end at once.
5. A service reports after its own work is saved, with item, run and step. An acknowledged message proves only that somebody received it. Report giving up as a failed result, also when a message goes to the dead letter queue.
6. In one transaction, the owner locks the item, saves the result under the unique key of run and step, checks for open essential steps, and closes the item if it is not final yet. It saves the next message there too.
7. A scheduled check marks overdue steps as timed out and applies the same rules. Measure normal times first, including waiting in the queue.
8. Keep a late result for information, but do not reopen a final item silently. Start a new run or make a visible correction.
9. Only when repeats are harmless, let the check send lost work again, a limited number of times. A new run has a new id, and old results no longer count.
10. Let every screen, report and notification read the owner's state or a copy of it. No other service works out the end by itself.
11. Compare copies by id and state for a closed period. Equal totals can hide one missing and one doubled item. Leave out items still on their way.
12. Alert on the age of the oldest open item per step, and when work waits but nothing finishes. Watch the scheduled check from outside.
13. Delete old step rows only for final items. Before a release changes the steps, make sure that open items can finish with their saved list.

## What must stay true
- **Every accepted item becomes final within a known time.** Without timeout and reconciliation-loop, one lost message leaves it "in progress" forever, with no error in the logs.
- **An item is done only when every essential step on its saved list has a result.** Without the saved list of fan-out-fan-in, a fast step ends before the others are registered, and the item is done too early.
- **One result per step counts.** Without idempotent-operations, a repeat lowers a counter twice, and the item is done while a step still runs.
- **A final state changes only through a visible new run or correction.** Without finite-state-machine, a late result turns "failed" into "done" after the customer was told.
- **When the last two steps end together, exactly one closes the item.** Without optimistic-concurrency-control or a lock, each sees the other as open and nobody closes it, or two notifications are sent.

## Tests worth having
- **Lost result:** Drop the result of one step. Expect: After its deadline the item is repaired or becomes final, and the step is named.
- **Last two at once:** Deliver the last two results in parallel, many times. Expect: Each item closes once, with one notification.
- **Repeat and late result:** Deliver step A twice while B runs. Then let B time out and deliver its result. Expect: The repeat does not close the item. The late result does not change the final state.
- **Different routes:** Send an item that skips a step, one with no parts, and one started from another screen. Expect: All become final and are tracked.
- **Alive but idle:** Block a worker while its health page answers and messages wait. Separately, stop the scheduled check. Expect: Both raise an alert.
- **Copies differ:** Remove one item from a copy and add another. Expect: The totals match, but the comparison by id finds both.

## DependencyTrack/hyades-apiserver
Server of Dependency-Track version 5, which checks lists of software components for vulnerabilities. Archived, because its code moved to DependencyTrack/dependency-track. License: Apache-2.0.

**Limits of this example:** The first two links show the older design with Kafka messages, now replaced by a workflow engine that the team wrote itself. Few teams should do that. The old design counted results, so by our reading a repeat could make the count match too early or go past it.

**Code and documents:**
- All five expected steps of an upload are saved in one transaction, each with the step before it. https://github.com/DependencyTrack/hyades-apiserver/blob/df5302fb0b75/apiserver/src/main/java/org/dependencytrack/persistence/WorkflowStateQueryManager.java#L248-L290
- A scan ends when the counts are equal. It fails only if the share of failed scans is above a limit. https://github.com/DependencyTrack/hyades-apiserver/blob/df5302fb0b75/apiserver/src/main/java/org/dependencytrack/persistence/jdbi/VulnerabilityScanDao.java#L36-L49
- The authors' reason for leaving steps that only react to messages. https://github.com/DependencyTrack/hyades-apiserver/blob/ed98638a8abc/docs/adr/002-workflow-orchestration.md#L17-L19

**What the authors wrote** (the part after the quote is our reading):
- 2023-03-07 (pull request, merged): "it was possible that the number of received scan results was equal to the number of sent scan commands, BEFORE all scan commands" Scans were marked complete too early. Since then the expected number is saved before sending. https://github.com/DependencyTrack/hyades-apiserver/pull/40
- 2023-04-21 (pull request, merged): "This PR fixes vulnerability scans for projects that were triggered manually to not be tracked for completion." A second way to start the work did not register it, so the follow-up steps never ran. https://github.com/DependencyTrack/hyades-apiserver/pull/113

## Chocobozzz/PeerTube
A video platform that people host themselves. Jobs and optional remote workers convert each video into several sizes. License: AGPL-3.0.

**Limits of this example:** It keeps a counter of open jobs, which cannot name the missing job or notice a repeat. Remote workers report over HTTP, not through a message queue.

**Code and documents:**
- One statement lowers the counter and returns it, so parallel jobs do not overwrite each other. It stops at zero, which hides extra reports. https://github.com/Chocobozzz/PeerTube/blob/0f75cdc2c9a5/server/core/models/video/video-job-info.ts#L95-L118
- A regular check stops jobs of remote workers that have stalled, with a time limit for each kind of job. https://github.com/Chocobozzz/PeerTube/blob/0f75cdc2c9a5/server/core/lib/schedulers/runner-job-watch-dog-scheduler.ts#L19-L54

**What the authors wrote** (the part after the quote is our reading):
- 2021-12-03 (commit): "Fix pending transcoding with failed job" The change also lowers the counter when a job fails. https://github.com/Chocobozzz/PeerTube/commit/025d858e7997
- 2026-01-30 (commit): "Do not wait all transcoding tasks to publish the video" The authors changed what "finished" means. A video can be published before all sizes exist. https://github.com/Chocobozzz/PeerTube/commit/0920f5fa822f

## goharbor/harbor
A registry for container images. A job service runs the tasks of an execution and reports to the core service by HTTP callback. License: Apache-2.0.

**Limits of this example:** The state of an execution is worked out from the tasks that exist. We found no saved expected number, so it could look finished while tasks are still being created.

**Code and documents:**
- A task accepts only a later status of the same run, or a newer run. Late and repeated reports change nothing. https://github.com/goharbor/harbor/blob/0bf149812295/src/pkg/task/dao/task.go#L216-L235
- A repair closes old executions. It looks only for running tasks, so by our reading one with a waiting task can become "Success". https://github.com/goharbor/harbor/blob/0bf149812295/src/pkg/task/sweep_manager.go#L188-L211

**What the authors wrote** (the part after the quote is our reading):
- 2022-09-21 (issue): "one execution might have more than 10000 tasks" All tasks updated one parent row and got in each other's way. Pull request 18434 now refreshes the parent a little later instead. https://github.com/goharbor/harbor/issues/17584
- 2023-07-17 (issue): "replication executions may show "Failed" status while still retrying" A user saw a final state that was not final. The issue was closed for inactivity, not by a fix. https://github.com/goharbor/harbor/issues/18944

## Lessons
- Save what you expect before you send work, on every path that can start an item (Dependency-Track).
- Prefer one row per step to a counter. A counter cannot name the missing step.
- "Finished" is a product decision (PeerTube). Write down which parts may be missing.
- Do not show "failed" while a retry is planned, and never let a repair job turn "unknown" into "success" (Harbor).
- Stay with messages and one table for few steps and one route. Many routes, joins, long waits and undo steps justify an engine, which must also be run and upgraded.

## What this does not show
We read the code and did not run it. No project here compares two copies by id or detects idle workers; the reports cover both. The flow, the tests and the limit for an engine are our own reasoning. We found no measured number of stuck items.

Links checked on 2026-12-24. No person has reviewed this page yet.

Online: https://glak.dev/architectures/know-when-an-item-is-finished-across-services/
