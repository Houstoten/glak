# Take in a stream of events and count each one once, even after crashes and resends

Receive a large stream of events, such as page views, usage or clicks, and store them so that totals are correct when a sender repeats an event, a worker crashes, or two workers handle the same part of the stream.

## In short

**Usual way:** Most teams accept that a message can arrive more than once, give each event an id, and remove repeats when they store or count. This is called at-least-once delivery, and it is the default of Kafka, so we are fairly sure. With a small number of events, one database table with a unique id is enough. You need the position and the output in one transaction when repeats cannot be removed by id or when exact totals are billed at high volume.

**Simpler option:** Have the sender create an event id. Insert each event into a PostgreSQL table with a unique constraint on that id and ignore conflicts. Count with a query. Reply with success only after commit. This is correct without a stream or stored positions.

**Too much when:** Approximate totals are enough, such as for a load graph. Volume is low enough to insert each event directly into one relational database.

**Traps:**
- **The same event sent twice changes the totals once.** A phone resends after a timeout, the broker stores two messages, and the customer is billed for two actions.
- **An event reported as accepted can still be processed after any worker crash.** A worker restarts, the events in its memory are gone, and the hour's total is too low.
- **The saved position never moves past output that is not stored.** checkpointing. The worker saves its position and crashes before storing; a gap appears in the report and nothing retries it.
- **Restarting a worker does not add a finished batch again.** checkpointing with idempotent-operations. The output is stored but the position is not; the batch runs again and the graph shows a false peak.

**Try first:** Accept an event, drop the reply, and let the sender retry with the same id. Expect: The total increases by one.

**Sources:**
- Apache Kafka documentation, delivery semantics: "Otherwise, Kafka guarantees at-least-once delivery by default" https://kafka.apache.org/41/design/design/
- Segment, a product that collects customer events, now part of Twilio, 2017: Phones lose the connection and send the same event again. Each event has an id, and a worker keeps the ids of four weeks on disk and drops repeats. The earlier version kept ids in memory and ran out of it when much data arrived at once. https://www.twilio.com/en-us/blog/insights/exactly-once-delivery
- apache/druid: The stream position and the list of new data files change in one database transaction. https://github.com/apache/druid/blob/0d83954fdc70/server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java#L465-L489
- apache/pinot: A row is checked, then its key is looked up. A repeat is counted in a metric and not stored. https://github.com/apache/pinot/blob/e94df878db83/pinot-segment-local/src/main/java/org/apache/pinot/segment/local/indexsegment/mutable/MutableSegmentImpl.java#L722-L735
- PostHog/posthog: Positions are saved in batch order, only after the work finishes, and never after a failure or for a partition given to another worker. https://github.com/PostHog/posthog/blob/91bf421c3992/nodejs/src/common/kafka/consumer/consumer-v2.ts#L575-L617

## Fits when
- Totals matter, for example for billing, usage limits, experiments or public statistics.
- Events pass through a queue or log that can deliver the same message again.
- Senders retry after a timeout, so the same event can arrive as two separate messages.

## Too much when
- Approximate totals are enough, such as for a load graph.
- Volume is low enough to insert each event directly into one relational database.

## Simpler option
Have the sender create an event id. Insert each event into a PostgreSQL table with a unique constraint on that id and ignore conflicts. Count with a query. Reply with success only after commit. This is correct without a stream or stored positions.

## What most teams do
Most teams accept that a message can arrive more than once, give each event an id, and remove repeats when they store or count. This is called at-least-once delivery, and it is the default of Kafka, so we are fairly sure. With a small number of events, one database table with a unique id is enough. You need the position and the output in one transaction when repeats cannot be removed by id or when exact totals are billed at high volume.

**The examples below:** PostHog follows the usual way, because it saves the position after the work and removes repeats by event identity. Druid and Pinot are analytics databases that solve this inside their own storage.
- Apache Kafka documentation, delivery semantics (official docs): "Otherwise, Kafka guarantees at-least-once delivery by default" The normal setup of the most known event log can deliver an event again, so the reader must handle repeats. https://kafka.apache.org/41/design/design/
- Apache Kafka documentation, idempotent updates (official docs): "In many cases messages have a primary key and so the updates are idempotent" Writing by a unique key is described as the common way to make a repeated message harmless. https://kafka.apache.org/41/design/design/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Segment, a product that collects customer events, now part of Twilio, 2017:** Phones lose the connection and send the same event again. Each event has an id, and a worker keeps the ids of four weeks on disk and drops repeats. The earlier version kept ids in memory and ran out of it when much data arrived at once. "approximately 0.6% of events that are ingested within a 4-week window are duplicate messages that we've already received" **For you:** Repeats from senders are normal, so give each event an id at the sender. With few events, a unique column in your database does the same work as this system. https://www.twilio.com/en-us/blog/insights/exactly-once-delivery
- **Transloadit, a small service for processing files, 2017:** After a large change of the code, usage was counted twice for two weeks, and the invoices of 25% of customers were too high. Each part passed its own tests, but the parts together gave wrong results. They calculated the month again from stored jobs and gave credit or refunds. "Transloadit mistakenly counted every byte towards the usage of affected customers twice." **For you:** An event id does not protect against your own code counting twice. Test the whole way from event to invoice, and keep the raw events so that you can count again. https://transloadit.com/blog/2017/07/usage-calculation-bug/

## Patterns in it
- [Idempotent Operations](patterns/idempotent-operations.md): The sender creates one id per event and reuses it for every resend. Storage keeps one row per id, or readers count distinct ids.
- [Message Broker](patterns/message-broker.md) (optional): Stores accepted events durably and in order within a partition, so that a worker can read them again after a crash. Needed when the volume is too high to insert each event directly.
- [Checkpointing](patterns/checkpointing.md) (optional): Saves the reading position together with the output, in one transaction. If that is impossible, saves it only after the output is stored. Needed when you read from a stream. Saving the position in the same transaction as the result is the stronger way. The usual way is to accept that an event may come twice and to ignore known ids.
- [Optimistic Concurrency Control](patterns/optimistic-concurrency-control.md) (optional): Accepts new output only if the stored position equals the position where that worker started. This stops an old or duplicate worker. Treat it as required if repeats are not also removed by event id.
- [Sharding](patterns/sharding.md) (optional): Sends events with the same id to the same partition, so that one worker can detect repeats without a shared lookup. Not needed if storage enforces unique ids.
- [Backpressure](patterns/backpressure.md) (optional): Limits batches in progress when storage is slow, so that workers do not run out of memory.
- [Orphan Cleanup](patterns/orphan-cleanup.md) (optional): Removes output files that were written but never published. It checks first that they are not in use.
- [Dead Letter Queue](patterns/dead-letter-queue.md) (optional): Keeps events that can never be processed, so that they do not block a partition or disappear.
- [Reconciliation](patterns/reconciliation.md) (optional): Compares accepted, stored, repeated and rejected counts, to reveal silent loss or double counting.
- [At-Least-Once Delivery](patterns/at-least-once-delivery.md): Output is stored first and the position second, and events that are read again are recognized by their id.
- [Consumer Group](patterns/consumer-group.md): Workers divide the partitions of the event topic. In the PostHog example, a worker does not save a position for a partition that it has given up.

## Related pages
- [Delete everything about a user or customer, in every store, and be able to show it](delete-a-users-data-completely.md)
- [Absorb a flood of messages without losing any or blocking normal work](absorb-a-flood-of-messages.md)
- [Fill or copy a large live table safely](backfill-a-large-table.md)
- [Import a large file from a user in the background and report the bad rows](import-a-large-file-from-a-user.md)

## How it fits together
Our summary, not evidence.
1. The sender creates the event id and event time once, before the first attempt. Every retry sends both unchanged. Compare ids only within one customer, or one customer can suppress the events of another by reusing an id.
2. The receiver checks the event, writes it to the broker, and replies with success only after the broker confirms it.
3. A worker starts from the position saved with the output, not from a separate guess.
4. It reads a batch and prepares output that others cannot see yet.
5. It removes or marks events whose id was already stored within the repeat window. The check and the write must be one atomic step, or all events with one id must go to one worker. Otherwise two workers can both see the id as new.
6. In one transaction, it publishes the output and moves the position, provided that the position has not changed.
7. If storage cannot do this, it stores the output first and the position second. The repeated batch is then removed by event id.
8. After an unclear reply, it checks whether the output was published before deleting or repeating anything.
9. Put an event that can never be processed aside with its reason, so that it does not block the events behind it. Do this only for errors in the event itself, not when storage is down.
10. Remove repeats before adding to totals. A repeated event cannot be taken out of a plain sum later.
11. If a needed position no longer exists in the broker, stop and alert. Do not jump forward silently.

## What must stay true
- **The same event sent twice changes the totals once.** A phone resends after a timeout, the broker stores two messages, and the customer is billed for two actions.
- **An event reported as accepted can still be processed after any worker crash.** A worker restarts, the events in its memory are gone, and the hour's total is too low.
- **The saved position never moves past output that is not stored.** checkpointing. The worker saves its position and crashes before storing; a gap appears in the report and nothing retries it.
- **Restarting a worker does not add a finished batch again.** checkpointing with idempotent-operations. The output is stored but the position is not; the batch runs again and the graph shows a false peak.

## Tests worth having
- **Lost reply to the sender:** Accept an event, drop the reply, and let the sender retry with the same id. Expect: The total increases by one.
- **Crash between output and position:** Kill the worker after the output is stored and before the position is saved, if these are separate steps. Expect: The batch is read again, and totals do not change.
- **Two workers, same range:** Start two workers from the same saved position and let both try to publish. Expect: Totals count each event once. If output and position share a transaction, one worker succeeds and the other publishes nothing.
- **Same id in two partitions:** Put two copies of one event in different partitions and process them at the same moment. Expect: The total increases by one, or the design guarantees that one id never reaches two partitions.
- **Unclear commit:** Commit successfully, but cut the connection before the worker receives the reply. Expect: The worker finds the published output and does not delete or repeat it.
- **Failed batch followed by a good one:** Make batch 1 fail while batch 2, read later, succeeds. Expect: The saved position stays before batch 1, and batch 1 is read again.
- **Late repeat:** Resend an event just inside and just outside the repeat window. Expect: The first is dropped. The second behaves as documented and is visible in a metric.
- **Count before cleanup:** Insert a repeated event and query immediately, before any background merge. Expect: The reported total is still correct.

## apache/druid
Apache analytics database, written in Java. Its ingestion tasks read Kafka and Kinesis streams. License: Apache-2.0.

**Limits of this example:** Druid protects the path from stream to storage, not from sender to stream. If a sender writes the same event to Kafka twice, this mechanism counts two events. The guarantee applies when transactions are enabled for the task. Data files are uploaded before the transaction, so a failure can leave unused files to clean up.

**Code and documents:**
- The stream position and the list of new data files change in one database transaction. https://github.com/apache/druid/blob/0d83954fdc70/server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java#L465-L489
- A task can publish only if it started exactly where the last commit ended. Too early and too late are handled differently. https://github.com/apache/druid/blob/0d83954fdc70/server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java#L2404-L2427
- The position changes only if nobody else changed it after it was read. https://github.com/apache/druid/blob/0d83954fdc70/server/src/main/java/org/apache/druid/metadata/IndexerSQLMetadataStorageCoordinator.java#L2456-L2474
- After a failed or unclear publish, the task checks what was really published before removing files. https://github.com/apache/druid/blob/0d83954fdc70/server/src/main/java/org/apache/druid/segment/realtime/appenderator/BaseAppenderatorDriver.java#L660-L686

**What the authors wrote** (the part after the quote is our reading):
- 2016-03-11 (commit): "can use dataSource metadata transactions to guarantee exactly-once ingestion" The first Kafka task already stored positions beside the data instead of relying on Kafka's own saved positions. https://github.com/apache/druid/commit/f22fb2c2cf89
- 2016-04-19 (commit): "This means that each segment will contain data from just one Kafka partition." Copies of a task must produce the same files from the same input. The authors accepted more, smaller files to get that. https://github.com/apache/druid/commit/08c784fbf642
- 2018-04-24 (pull request, merged): "would not match what's actually in the segment and exactly-once semantics would be violated" The transaction alone was not enough, because two attempts shared one file path. Each attempt now writes to its own path. https://github.com/apache/druid/pull/5692
- 2025-07-09 (pull request, merged): "it may take long time to observe such exception is raised" When Kafka had already deleted needed events, the task waited quietly. If automatic reset is off, it now publishes what it has and fails, so that people notice. https://github.com/apache/druid/pull/18226
- 2026-10-07 (pull request, merged): "It is difficult to fix the number of retries since publish times may vary" The position check forces tasks to publish in order. Waiting for the earlier task replaced guessing a number of retries. https://github.com/apache/druid/pull/20505
- 2026-12-21 (pull request, still open): "This PR fixes streaming segment publish 404 failures" A later problem of the change above. While the process that manages the tasks restarts, a finished task cannot find it and publishing fails. This fix was still open when we checked. https://github.com/apache/druid/pull/21262

## apache/pinot
Apache analytics database for fast queries on fresh data, written in Java. It can drop repeated stream events by primary key. License: Apache-2.0.

**Limits of this example:** Known keys are held in memory, so a time limit is often needed, and a repeat after that limit is counted. The stream must be partitioned by the primary key. A key is recorded before the row is stored, so rows must be checked first. Completing a segment takes three separate ZooKeeper steps, not one transaction, and needs repair logic for a stop in the middle.

**Code and documents:**
- A row is checked, then its key is looked up. A repeat is counted in a metric and not stored. https://github.com/apache/pinot/blob/e94df878db83/pinot-segment-local/src/main/java/org/apache/pinot/segment/local/indexsegment/mutable/MutableSegmentImpl.java#L722-L735
- Checking for a key and recording it is one atomic step. Keys past the time limit count as new. https://github.com/apache/pinot/blob/e94df878db83/pinot-segment-local/src/main/java/org/apache/pinot/segment/local/dedup/ConcurrentMapPartitionDedupMetadataManager.java#L112-L140
- A server must load the known keys before it reads new events. https://github.com/apache/pinot/blob/e94df878db83/pinot-core/src/main/java/org/apache/pinot/core/data/manager/realtime/RealtimeTableDataManager.java#L276-L281
- The end position is saved with the finished segment's details, and only if that record has not changed. https://github.com/apache/pinot/blob/e94df878db83/pinot-controller/src/main/java/org/apache/pinot/controller/helix/core/realtime/PinotLLCRealtimeSegmentManager.java#L837-L863

**What the authors wrote** (the part after the quote is our reading):
- 2022-05-16 (pull request, merged): "for the stream to be partitioned by the primary key" The first version kept detection local to one server. That is fast, but puts a condition on how senders write events. https://github.com/apache/pinot/pull/8708
- 2022-06-19 (pull request, merged): "we will skip ingesting the record but not fail the ingestion, which can cause data inconsistency" Checking readiness for each record could lose events when ZooKeeper was unavailable. The check moved to the start. https://github.com/apache/pinot/pull/8923
- 2023-04-06 (issue): "this will require 36 GB just for keys" A user calculated the cost of remembering about a billion keys. Exact detection over a long period is expensive. https://github.com/apache/pinot/issues/10571
- 2024-08-19 (pull request, merged): "new records would be dropped by the existence of stale dedup metadata" Keys past their time limit stayed until a late cleanup and caused new events to be dropped. Expiry must also be checked when a key is read. https://github.com/apache/pinot/pull/13848
- 2026-09-08 (pull request, merged): "producing duplicate first-row inserts on those keys" Cleanup could remove keys while the same keys were being loaded. The time marker now moves only after loading succeeds. https://github.com/apache/pinot/pull/19512
- 2026-11-06 (issue): "the server can run out of heap before recovery completes" A new server loaded old keys and did not know yet which of them had passed the time limit. The report counts 189 million keys and a memory of 32 GB that was 99 percent full, although keys should be kept for only four hours. The issue was open when we checked. https://github.com/apache/pinot/issues/20172

## PostHog/posthog
Product analytics platform, written in Python, TypeScript and Rust. Events go through Kafka into ClickHouse. License: MIT.

**Limits of this example:** The position is saved after the work, not together with it, so repeated processing is expected. ClickHouse removes repeats later, during background merges, and until then a plain count can include them. Repeats merge only if the sort key matches: the uuid, but also team, event name, user id and day. A resend with another day is kept. The repository has two Kafka consumers, chosen by a setting; the link shows the newer one. It also holds a separate Rust service, kafka-deduplicator, that can detect repeats before storage, but no longer by uuid. We did not check where it runs. Files under ee/ have a separate licence.

**Code and documents:**
- Positions are saved in batch order, only after the work finishes, and never after a failure or for a partition given to another worker. https://github.com/PostHog/posthog/blob/91bf421c3992/nodejs/src/common/kafka/consumer/consumer-v2.ts#L575-L617
- The events table uses a ClickHouse engine that merges rows with the same sort key and keeps the newest. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/models/event/sql.py#L211-L212
- The event uuid is part of the sort key, together with fields that must also match. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/models/event/sql.py#L334-L347

**What the authors wrote** (the part after the quote is our reading):
- 2025-07-04 (pull request, merged): "The goal is to measure the scale of duplicate events in our ingestion pipeline" The authors began by counting repeats with a five-minute memory in Redis, without dropping anything. https://github.com/PostHog/posthog/pull/34574
- 2025-07-27 (pull request, merged): "CH uses UUID for deduplication, we should use the same logic" The new check and the storage layer had different ideas of "the same event". One shared definition is needed. https://github.com/PostHog/posthog/pull/35688
- 2025-10-02 (pull request, merged): "This logic is no longer needed, we can remove it" The Redis check was removed within three months, with no detailed reason. A separate deduplication service was being built at that time; we infer that it was the replacement. https://github.com/PostHog/posthog/pull/38987
- 2026-01-21 (pull request, merged): "there seems to be little to no value on keeping this logic" The separate service stopped comparing uuids and kept its comparison by time, team, user and event name. Few repeats were found only by uuid, most of them came from one client library, and the check was costly. The service and the storage again define "the same event" differently. https://github.com/PostHog/posthog/pull/45542
- 2026-10-13 (pull request, merged): "`sharded_events` is a ReplacingMergeTree that collapses these copies on merge." A newer table for flag calls lacked this and counted too high. The new definition copies the events table, but existing tables must be recreated by hand. https://github.com/PostHog/posthog/pull/116519
- 2026-11-11 (pull request, merged): "The v1 consumer stores the offset of the failed batch, so Kafka does not redeliver it after the restart." The older consumer moved past failed work and lost events. The authors accept that a batch that always fails now blocks its partition. https://github.com/PostHog/posthog/pull/133279

## Lessons
- There are two sources of repeats. Druid's transaction handles worker crashes; only an event id, as in Pinot and PostHog, handles sender retries.
- Save the position with the output where possible. Druid does this in one transaction.
- A correct transaction is not enough if two attempts overwrite the same file. Druid gives each attempt its own path.
- Never save a position past a failed batch, even when later batches succeed (PostHog).
- Decide how long to remember ids, and calculate the memory first, also for a new server that must load them all. Pinot users met this limit.
- If storage removes repeats later, as in PostHog's events table, a plain count can be too high until then. Count distinct ids when the number must be exact.
- Choose the table's duplicate key before storing data. PostHog had to plan a new table to add one later.
- Use one definition of "the same event" everywhere (PostHog).
- When events are gone, fail loudly. Druid changed from waiting to failing when automatic reset is off.

## What this does not show
The advice on ids for each customer and on putting bad events aside is our own, and so are the failure tests. We read the code and did not run it. No example compares its totals with an independent count.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/ingest-events-without-double-counting/
