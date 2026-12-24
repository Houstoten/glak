# Absorb a flood of messages without losing any or blocking normal work

Keep a queue or stream from losing messages, or from holding up normal work, when far more arrive than can be processed, for example during a replay or an import.

## In short

**Usual way:** In our judgement, most teams start with one broker or job library, a few named queues and a fixed number of workers, and leave the limits at their defaults. The defaults differ a lot, and several of them delete old messages without an error for the sender. You need more when an import or one customer delays everyone else, or when a backlog could last longer than the broker keeps messages.

**Simpler option:** Keep the broker or job library you have. Add one queue for bulk work with one or two workers of its own. Let the import or replay read its source in small batches, and send the next batch only while the bulk queue is short. The rest waits safely in the file or table. Alert on the age of the oldest message. Add automatic scaling only when a fixed number of workers is too slow.

**Too much when:** The caller waits for the answer. Refuse early instead, see shed-load-under-pressure. Losing old messages is fine, such as live positions. Set a short limit that deletes the oldest.

**Traps:**
- **No message disappears without a count and an alert.** Without a chosen behaviour in bounded-queue, a full queue may delete the oldest orders. It looks healthy, because it never grows past its limit.
- **Live work keeps its speed while bulk work waits.** Without bulkhead, a password email waits behind 500,000 imported rows.
- **More workers never take more than their share.** Without a maximum in horizontal-scaling, a slow database makes the backlog grow, the scaler adds workers, and they make the database slower.
- **A message sent again changes nothing if the first one worked.** Without idempotent-operations, a repair repeats the effect of messages that were not lost.

**Try first:** Set a small limit in a test copy of the broker, stop the consumers and publish more than fits. Expect: The sender sees each refusal and keeps the message, or the loss is counted and raises the alert.

**Sources:**
- RabbitMQ documentation, queue length limit: "messages from the front of the queue (i.e. the oldest messages in the queue)" https://www.rabbitmq.com/docs/maxlength
- Buttondown, a service for sending newsletters, 2026: Batches of one very large newsletter went over a sending limit and were put back with their old deadline, so workers kept taking them first. Finished jobs fell from about 4,800 to 370 a minute. The scaler added workers, and these held the database connections that the website needed. Going from 40 to 10 workers helped most. A second, smaller backlog came later, while the number of workers was still reduced by hand, and nobody noticed it then. https://buttondown.com/blog/incident-0035
- zulip/zulip: One setting adds the lane to the list of queues that get a worker. https://github.com/zulip/zulip/blob/4351355c35c1/puppet/zulip/manifests/app_frontend_base.pp#L176-L186
- PostHog/posthog: A batch that the sender marked as an import goes to its own lane. https://github.com/PostHog/posthog/blob/91bf421c3992/rust/capture/src/v1/analytics/process.rs#L762-L779
- mastodon/mastodon: Work for local users has the highest weight. The queue used for imports (pull) is among the lowest. https://github.com/mastodon/mastodon/blob/aa681189f3ef/config/sidekiq.yml#L2-L10

## Fits when
- Imports, replays or one large customer use the same queue or workers as everyday work.
- Producers can be faster than consumers for longer than a few minutes.

## Too much when
- The caller waits for the answer. Refuse early instead, see shed-load-under-pressure.
- Losing old messages is fine, such as live positions. Set a short limit that deletes the oldest.

## Simpler option
Keep the broker or job library you have. Add one queue for bulk work with one or two workers of its own. Let the import or replay read its source in small batches, and send the next batch only while the bulk queue is short. The rest waits safely in the file or table. Alert on the age of the oldest message. Add automatic scaling only when a fixed number of workers is too slow.

## What most teams do
In our judgement, most teams start with one broker or job library, a few named queues and a fixed number of workers, and leave the limits at their defaults. The defaults differ a lot, and several of them delete old messages without an error for the sender. You need more when an import or one customer delays everyone else, or when a backlog could last longer than the broker keeps messages.

**The examples below:** Zulip and Mastodon are close to the usual way, with named queues and few workers. PostHog is special, because it takes in a very large stream of events and has a separate lane for imports and for overflow.
- RabbitMQ documentation, queue length limit (official docs): "messages from the front of the queue (i.e. the oldest messages in the queue)" When a length limit is set and reached, RabbitMQ drops or dead-letters the oldest messages by default. https://www.rabbitmq.com/docs/maxlength
- Kafka 4.1 documentation, topic settings (official docs): "This represents an SLA on how soon consumers must read their data." Kafka keeps messages for a set time, 7 days by default, and deletes them after it, so slow consumers lose data. https://kafka.apache.org/41/generated/topic_config.html
- KEDA 2.17 documentation, scaler for Apache Kafka (official docs): "if there are more number of consumers than the number of partitions in a topic, then extra consumer will have to sit idle" A widely used scaler limits the number of Kafka consumers to the number of partitions by default. https://keda.sh/docs/2.17/scalers/apache-kafka/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Buttondown, a service for sending newsletters, 2026:** Batches of one very large newsletter went over a sending limit and were put back with their old deadline, so workers kept taking them first. Finished jobs fell from about 4,800 to 370 a minute. The scaler added workers, and these held the database connections that the website needed. Going from 40 to 10 workers helped most. A second, smaller backlog came later, while the number of workers was still reduced by hand, and nobody noticed it then. "the worker fleet scaled up to its maximum of 40 instances, and that is what took down the web app" **For you:** Set the maximum number of workers by the shared database connections, give a delayed job a later start time, and alert on the backlog. https://buttondown.com/blog/incident-0035
- **Slack, a team chat product, with 1.4 billion jobs a day at that time, 2017:** A slow database held up the jobs, and Redis reached its memory limit. New jobs could not be added, and waiting jobs could not be taken out either, even after the database was well again. People had to repair it by hand. Slack then put Kafka, which stores on disk, in front of Redis and limited the speed between them. "our system actually required a bit of free Redis memory in order to dequeue a job" **For you:** Stop adding work well before the broker is full, because emptying it can need memory too. A small team can do this with a limit and does not need a second broker. https://slack.engineering/scaling-slacks-job-queue/
- **Fly.io, a hosting company, about the background jobs of its own dashboard, 2026:** Long billing jobs got stuck and other jobs piled up behind them. More workers and restarts helped for a while, then everything stopped again. The cause was database connections without a proper time limit. The team added time limits and a separate queue. "We also separated billing / usage jobs into their own queue to avoid blocking other tasks that need to be processed." **For you:** Find out why the workers are slow before you add more of them. More workers can get stuck in the same way. https://fly.io/infra-log/sidekiq-backlog-usage/

Not found: A first-hand report by a small team that lost messages because of a length limit or the keeping time of a broker.

## Patterns in it
- [Bulkhead](patterns/bulkhead.md): Gives bulk and live work separate queues, workers and limits.
- [Bounded Queue](patterns/bounded-queue.md): Sets a limit in messages or bytes for each queue, and a chosen behaviour when it is reached.
- [Backpressure](patterns/backpressure.md): Makes the bulk sender wait while its queue is long. Otherwise an import can fill the broker, which then stops all senders.
- [Idempotent Operations](patterns/idempotent-operations.md): Makes a message that is sent again harmless. Needed before any replay.
- [Metrics Collection](patterns/metrics-collection.md): Shows for each lane the age of the oldest message and the messages refused, expired or dropped.
- [Dead Letter Queue](patterns/dead-letter-queue.md) (optional): Keeps messages that failed or were pushed out.
- [Horizontal Scaling](patterns/horizontal-scaling.md) (optional): Adds consumers when the backlog grows, up to a maximum that the database and paid services can carry.
- [Reconciliation](patterns/reconciliation.md) (optional): Compares the ids in the source (an outbox table, a file) with the results.
- [Autoscaling](patterns/autoscaling.md): Sets the number of queue workers from the backlog, with a maximum that the database can carry.

## Related pages
- [Shed load under pressure](shed-load-under-pressure.md)
- [Run models on your own or rented GPUs](run-models-on-your-own-gpus.md)
- [Take in a stream of events and count each one once, even after crashes and resends](ingest-events-without-double-counting.md)
- [Send webhooks to customers' servers reliably and safely](send-webhooks-reliably.md)

## How it fits together
Our summary, not evidence.
1. Write down what each queue does at its limit. RabbitMQ has no length limit unless you set one; with one, it removes the oldest messages by default. The setting reject-publish refuses new ones. Kafka deletes by age, after 7 days by default, whether or not a message was read. Amazon SQS deletes after 4 days by default, 14 at most. A NATS JetStream stream has no limit at first and deletes the oldest once you set one. Redis with a memory limit refuses writes under the noeviction policy; other policies can delete keys.
2. If work must not be lost, refuse new messages and make the sender keep them. In RabbitMQ turn on publisher confirms (the broker answers each publish), otherwise the sender does not learn of a refusal.
3. When memory or disk runs low, RabbitMQ stops reading from every connection that publishes, in the whole cluster. A web request that publishes then hangs. So limit the bulk queue well below that point, and publish with a timeout.
4. Mark bulk work at its source and send it to its own lane, with its own workers, limit and alert. Start its workers before you send to it. Keep the mark in the message, because a replay should usually not send emails or bill again.
5. Feed the bulk lane slowly. Read a batch from the source, save the position, and wait while the lane is long.
6. Set the number of consumers. You need arrivals per second times seconds per message. The maximum is the smallest of: free database connections divided by those one worker uses, free memory divided by the use of one worker (with the messages it fetches in advance), and the quota or budget of paid calls. Share it between the lanes and leave room for the web application.
7. If you scale by backlog, set the maximum yourself. KEDA, a common scaler for Kubernetes, allows 100 copies by default. AWS Lambda can grow to the whole account limit from one SQS queue. In Kafka, consumers beyond the number of partitions sit idle.
8. When a job meets a quota, give it a later start time. Put back at the front, it keeps the workers busy with nothing.
9. In an incident, stop the damage first: pause the bulk sender, not the live lane. Then protect what is there: raise the keeping time or limit before messages expire. Then find the slow step. Add workers only if the database is not the slow part; otherwise remove some.
10. Write down each manual change with its old value and owner. Afterwards save it in the configuration or undo it.
11. Find what was lost: compare the ids in the source with the ids in the results. Send the missing ones again only after repeats are harmless and the cause is fixed. Use the bulk lane, the same ids and a slow speed. Compare a version or time before writing, so that an old message does not overwrite newer data.

## What must stay true
- **No message disappears without a count and an alert.** Without a chosen behaviour in bounded-queue, a full queue may delete the oldest orders. It looks healthy, because it never grows past its limit.
- **Live work keeps its speed while bulk work waits.** Without bulkhead, a password email waits behind 500,000 imported rows.
- **More workers never take more than their share.** Without a maximum in horizontal-scaling, a slow database makes the backlog grow, the scaler adds workers, and they make the database slower.
- **A message sent again changes nothing if the first one worked.** Without idempotent-operations, a repair repeats the effect of messages that were not lost.

## Tests worth having
- **Full queue:** Set a small limit in a test copy of the broker, stop the consumers and publish more than fits. Expect: The sender sees each refusal and keeps the message, or the loss is counted and raises the alert.
- **Import beside live work:** Start the largest expected import and send a live message every second. Expect: Live messages finish in their usual time. The bulk queue stays under its limit.
- **Maximum workers:** Run every lane at its maximum number of workers and use the web application. Expect: Web requests do not wait for a database connection, and paid calls stay under the quota.
- **Next release after an incident:** Change a limit and a worker count by hand, then deploy and restart the broker in a test environment. Expect: You know which change stayed, and a check reports the difference from the saved configuration.

## zulip/zulip
Zulip, a team chat application in Python. Background work goes through RabbitMQ, with one worker for most queues. License: Apache-2.0.

**Limits of this example:** The queues are declared without a length limit, so a flood fills memory or disk first. The extra lanes are off by default. The estimated time to clear ignores new arrivals.

**Code and documents:**
- One setting adds the lane to the list of queues that get a worker. https://github.com/zulip/zulip/blob/4351355c35c1/puppet/zulip/manifests/app_frontend_base.pp#L176-L186
- The alert is about the time to clear each queue, not about its length. https://github.com/zulip/zulip/blob/4351355c35c1/scripts/lib/check_rabbitmq_queue.py#L127-L138

**What the authors wrote** (the part after the quote is our reading):
- 2026-08-20 (pull request, merged): "latency-sensitive jobs in that queue" Exports and imports of many minutes held up short jobs such as marking messages as read. The authors added an optional queue for the long jobs. https://github.com/zulip/zulip/pull/39985
- 2026-08-31 (pull request, merged, comment): "an additional queue comes with additional complexity of management, tracking and alerting thresholds" A reviewer asked if more workers on one queue would do. He later noted that as many long jobs as workers still block it, and accepted the change. https://github.com/zulip/zulip/pull/39985#issuecomment-5484885016

## PostHog/posthog
PostHog, a product analytics platform. Events and imports of old data go through Kafka. License: MIT, except the ee directory.

**Limits of this example:** Far more traffic than an ordinary team has. We did not check how long its topics keep messages or how consumers scale.

**Code and documents:**
- A batch that the sender marked as an import goes to its own lane. https://github.com/PostHog/posthog/blob/91bf421c3992/rust/capture/src/v1/analytics/process.rs#L762-L779
- One key that sends too much is moved to an overflow lane instead of being refused. https://github.com/PostHog/posthog/blob/91bf421c3992/rust/capture/src/v1/analytics/process.rs#L787-L820

**What the authors wrote** (the part after the quote is our reading):
- 2023-02-13 (pull request, merged): "re-produce events that exceed capacity to the OVERFLOW topic" Events above a limit move to a second topic with its own consumer, instead of being dropped. https://github.com/PostHog/posthog/pull/14211
- 2026-10-19 (pull request, merged): "can have free migration events included in realtime billable usage" Separate lanes did not separate the effects. Billing must also know that a message is an import. https://github.com/PostHog/posthog/pull/119837

## mastodon/mastodon
Mastodon, a social network server. Jobs run in Sidekiq, a Ruby job library that keeps its queues in Redis. License: AGPL-3.0.

**Limits of this example:** It chose differently. By default one process reads all queues with weights, so long jobs can hold all five threads. An import pushes its rows as jobs without waiting for the queue to empty.

**Code and documents:**
- Work for local users has the highest weight. The queue used for imports (pull) is among the lowest. https://github.com/mastodon/mastodon/blob/aa681189f3ef/config/sidekiq.yml#L2-L10
- The admin page warns when no running process reads one of the queues. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/models/admin/server_check/sidekiq_process_runner.rb#L24-L27

**What the authors wrote** (the part after the quote is our reading):
- 2022-11-09 (pull request, merged): "Allows local activity to not be affected by heavy federation activity." Traffic from other servers got its own queue, so that it does not delay local users. https://github.com/mastodon/mastodon/pull/20264
- 2022-11-11 (pull request, merged, comment): "It took me a while to catch that I wasn't running the ingress queue yet" An operator updated, but no worker read the new queue. He says that the admin page did show the warning. https://github.com/mastodon/mastodon/pull/20264#issuecomment-1312225643

## Lessons
- A confirmed publish proves that the broker stored the message, not that it will still be there when a worker comes.
- A short queue proves little. It is also short after messages were dropped. In Kafka, a consumer whose position was deleted jumps to the newest message by default (auto.offset.reset is latest), and the backlog reads as zero. With none it stops with an error instead.
- A dead letter queue can lose messages too. RabbitMQ moves them without a guarantee by default. In a standard SQS queue the age counts from the first send, so give the dead letter queue the longer keeping time.
- The time to clear a backlog is its size divided by the spare speed: messages finished per second minus messages arriving.
- At most one policy applies to a RabbitMQ queue. An emergency policy with only a new length limit replaces the old one, together with its dead letter setting. Copy all settings.
- Manual changes end differently. A RabbitMQ memory limit set by command is gone when the server restarts. A worker count set by hand may be changed back by the scaler or the next release. A paused consumer stays paused.

## What this does not show
Our own advice: the number of workers, feeding in batches, the order of steps in an incident, finding and sending again what was lost, and the failure tests. That a confirmed publish or a short queue proves little, and how manual changes end, is partly our conclusion from the documentation. No example shows a repair after loss. We read the code and did not run it. Broker defaults come from the official documentation read on 2026-12-24 (RabbitMQ 4.4, Kafka 4.1, Amazon SQS, AWS Lambda, NATS JetStream, Redis, KEDA 2.17). Hosted and older versions can differ. Related pages: background-jobs-with-retries, ingest-events-without-double-counting, keep-parallel-jobs-and-their-costs-apart.

Links checked on 2026-12-24. No person has reviewed this page yet.

Online: https://glak.dev/architectures/absorb-a-flood-of-messages/
