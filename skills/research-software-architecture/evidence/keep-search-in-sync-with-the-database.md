# Keep a search index in step with the database without losing or reversing changes

Copy every committed create, edit and delete from the main database to a search index within seconds, so that a crash, a retry or a rebuild never leaves missing, outdated or deleted records in search results.

## In short

**Usual way:** Most teams can start with the text search of their database, where nothing has to be kept in step. With a separate search engine, the common way is a hook in the application that queues an update after each save, plus a command that rebuilds the whole index. Laravel's search library works like this; we found no survey. You need the outbox and regular comparison on this page when lost updates matter or when other programs also write to the tables.

**Simpler option:** Use the database's built-in search, such as a PostgreSQL generated tsvector column with a GIN index. The index then changes in the same transaction as the row, and there is nothing to synchronise. Move to a separate index only when you need its features. The usual next step is a job that updates the index after the change is saved, plus a regular full rebuild that repairs missed changes. Go further only when a gap until the next rebuild does harm.

**Too much when:** The database's own full-text search is good enough. The data changes rarely, and a full rebuild every night is acceptable.

**Traps:**
- **Every committed change is sent to the index without waiting for a repair run.** outbox. The server crashes after the database commit and before the index call; the new record exists but cannot be found until the comparison job repairs it.
- **Processing the same change twice gives the same document.** A worker that restarts adds a second copy, and the user sees the result twice.
- **An older version never replaces a newer one.** Two workers finish in the wrong order, and search shows the old title until the next edit.
- **A short index outage delays changes but does not lose them.** retry. Everything edited during a five-minute outage stays outdated in search until the comparison job or the next edit.

**Try first:** Kill the server immediately after the database commit, then restart everything. Expect: The change appears in search without another edit.

**Sources:**
- Laravel documentation, Scout introduction: "Using model observers, Scout will automatically keep your search indexes in sync with your Eloquent records." https://laravel.com/docs/12.x/scout
- Mehmet Sezer, a senior software engineer, about his team’s product, 2026: The team copied changes from its database to Elasticsearch. New changes were not searchable at once, a failed index write could not be replayed, and there was one more system to run. When it moved to PostgreSQL it also moved search there. The middle response time was 45 ms instead of 35 ms, which was fine for this endpoint with little traffic. https://mhmtszr.github.io/articles/postgresql-full-text-search
- zulip/zulip: A trigger logs the message id in the same transaction as the insert or edit, and another sends a wake-up. https://github.com/zulip/zulip/blob/1759994e4382/zerver/migrations/0001_squashed_0569.py#L105-L114
- wikimedia/mediawiki-extensions-CirrusSearch: A page change queues a refresh job. Direct edits get a different priority from indirect changes. https://github.com/wikimedia/mediawiki-extensions-CirrusSearch/blob/3557d8d6b346/includes/ChangeListener.php#L175-L194
- debezium/debezium: PostgreSQL may discard its log only up to the position that Debezium has committed. https://github.com/debezium/debezium/blob/8ca8b7a5ddf6/debezium-connector-postgres/src/main/java/io/debezium/connector/postgresql/PostgresStreamingChangeEventSource.java#L697-L731

## Fits when
- Search runs in a separate index, such as Elasticsearch or OpenSearch, while another database holds the real data.
- Records are edited or deleted often, and wrong search results confuse users or expose removed content.
- The index must be rebuilt while users keep editing.

## Too much when
- The database's own full-text search is good enough.
- The data changes rarely, and a full rebuild every night is acceptable.

## Simpler option
Use the database's built-in search, such as a PostgreSQL generated tsvector column with a GIN index. The index then changes in the same transaction as the row, and there is nothing to synchronise. Move to a separate index only when you need its features. The usual next step is a job that updates the index after the change is saved, plus a regular full rebuild that repairs missed changes. Go further only when a gap until the next rebuild does harm.

## What most teams do
Most teams can start with the text search of their database, where nothing has to be kept in step. With a separate search engine, the common way is a hook in the application that queues an update after each save, plus a command that rebuilds the whole index. Laravel's search library works like this; we found no survey. You need the outbox and regular comparison on this page when lost updates matter or when other programs also write to the tables.

**The examples below:** Zulip follows the simple way and keeps search inside PostgreSQL. CirrusSearch uses the common jobs after a save, but at the size of Wikipedia. Debezium is a tool for reading database logs, which most applications do not need for search.
- Laravel documentation, Scout introduction (official docs): "Using model observers, Scout will automatically keep your search indexes in sync with your Eloquent records." A widely used library updates the index from hooks in the application, not from an outbox or the database log. https://laravel.com/docs/12.x/scout
- Laravel documentation, Scout database engine (official docs): "For many applications, this is the simplest and most practical way to add search - no external service or additional infrastructure required." Search inside the existing database is the recommended start for many applications. https://laravel.com/docs/12.x/scout

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Mehmet Sezer, a senior software engineer, about his team’s product, 2026:** The team copied changes from its database to Elasticsearch. New changes were not searchable at once, a failed index write could not be replayed, and there was one more system to run. When it moved to PostgreSQL it also moved search there. The middle response time was 45 ms instead of 35 ms, which was fine for this endpoint with little traffic. "Users often did not see their own just-written changes" **For you:** Before you build the synchronisation, test whether the search in your database is enough; the author suggests it for up to a few million documents and low hundreds of queries per second. https://mhmtszr.github.io/articles/postgresql-full-text-search
- **Outschool, a marketplace for online classes for children, 2021:** Search in PostgreSQL could not handle spelling mistakes and long queries. The team reads the database log with Debezium and Kafka. A changed row is only a signal: a normal SQL query then builds the whole search document again. They wrote this after a few months in production. "we would have two sources of truth for our data which could potentially become out of sync" **For you:** Use a change only as a signal and rebuild the document with SQL; Kafka is worth it only if other systems need the same changes, as here the data warehouse. https://engineering.outschool.com/posts/journey-to-better-search/

Not found: A report with numbers about lost or late updates before and after an outbox or a comparison job. GoCardless wrote about lost updates, but its site refuses scripts.

## Patterns in it
- [Search Index](patterns/search-index.md): Answers searches from a copy that can be deleted and built again. The database stays the only source of truth.
- [Outbox Pattern](patterns/outbox.md) (optional): Records "record X changed" in the same transaction as the change. A database trigger writing to a log table also works. Needed when a missing update is not acceptable until the next full rebuild.
- [Idempotent Operations](patterns/idempotent-operations.md): Treats a change as "refresh record X". The worker reads the current row and writes the whole document under the record's id, or deletes it.
- [Optimistic Concurrency Control](patterns/optimistic-concurrency-control.md): Gives each document the row's version. The index rejects a write older than what it already holds.
- [Retry](patterns/retry.md): Keeps a change until the index confirms it, and tries again with increasing delays.
- [Reconciliation](patterns/reconciliation.md): Regularly compares ids and versions in both stores, then queues repairs for missing, old and leftover documents.
- [Change Data Capture (CDC)](patterns/change-data-capture.md) (optional): Replaces the outbox by reading the database's own log. Useful when many programs write to the tables.
- [Request Batching](patterns/request-batching.md) (optional): Sends many documents in one bulk request. Check the result of each item, not only the request.
- [Dead Letter Queue](patterns/dead-letter-queue.md) (optional): Sets aside a document that the index always rejects, so that it does not block others.
- [Eventual Consistency](patterns/eventual-consistency.md) (optional): Makes the delay explicit. Right after a save, show the user's own change from the database, not from search.
- [Polling Publisher](patterns/polling-publisher.md) (optional): Reads waiting outbox rows at start and on a timer, and removes them only after the index confirms. Needed with an outbox, not with change-data-capture.
- [Publish After Commit](patterns/publish-after-commit.md) (optional): Wakes the worker only once the change is visible. It is a hint and can be lost, so it does not replace the outbox.
- [Snapshot Then Subscribe](patterns/snapshot-then-subscribe.md) (optional): Joins a rebuild with live changes, so that nothing between the two is missed and a live change wins over an older row.

## Related pages
- [Take a payment or order and reliably tell other services](pay-and-notify.md)
- [Choose how application data reaches a warehouse for reports](move-app-data-to-a-warehouse.md)
- [Delete everything about a user or customer, in every store, and be able to show it](delete-a-users-data-completely.md)
- [Keep a copy of your data in another team's or company's system up to date](keep-a-copy-in-another-system-up-to-date.md)

## How it fits together
Our summary, not evidence.
1. In one transaction, change the row, increase its version, and add the id and new version to the outbox. For a delete, the outbox row is the only place that still holds the version.
2. After commit, wake the worker. Treat the wake-up only as a hint; the worker also checks the outbox at start and on a timer.
3. The worker claims a batch of outbox rows and removes repeated ids.
4. It reads the current rows from the primary database, not from a replica that may be behind.
5. It sends full documents with the record id and version. For a missing row, it sends a delete with the version from the outbox.
6. Keep a deletion marker if an old write can arrive late. Elasticsearch by default remembers a deleted document's version for only 60 seconds.
7. It checks the result of each item. A "newer version already stored" reply counts as success.
8. It removes only the outbox rows that it read, by outbox row id and not by record id, and only after the index confirms them. A change that arrived meanwhile then keeps its own row. Other failures stay for a later attempt.
9. To rebuild, fill a new index in pages while live changes go to both indexes, compare them, then switch the alias.
10. A scheduled job compares the two stores and queues any difference through the same outbox.
11. Alert on the age of the oldest outbox row and on the number of repairs.

## What must stay true
- **Every committed change is sent to the index without waiting for a repair run.** outbox. The server crashes after the database commit and before the index call; the new record exists but cannot be found until the comparison job repairs it.
- **Processing the same change twice gives the same document.** A worker that restarts adds a second copy, and the user sees the result twice.
- **An older version never replaces a newer one.** Two workers finish in the wrong order, and search shows the old title until the next edit.
- **A short index outage delays changes but does not lose them.** retry. Everything edited during a five-minute outage stays outdated in search until the comparison job or the next edit.
- **Any difference, whatever its cause, is found and repaired within a known time.** reconciliation. A dropped job or a manual database fix leaves a deleted page in search results indefinitely.

## Tests worth having
- **Crash after commit:** Kill the server immediately after the database commit, then restart everything. Expect: The change appears in search without another edit.
- **Crash before confirmation is recorded:** Kill the worker after the index accepts a batch and before the outbox rows are removed. Expect: The batch is sent again, and each record still has exactly one document.
- **Reversed order:** Pause worker A holding version 1, let worker B index version 2, then resume A. Expect: The index keeps version 2, and A's write is counted as finished.
- **Late write after delete:** Delete a record while an older update for it is still waiting to be sent. Expect: The record does not return to search.
- **Edit during rebuild:** Edit one record and delete another after the rebuild has read them and before it has written them. Expect: After the switch, the new index holds the edited version, and the deleted record is absent.
- **Hidden damage:** Delete one document and change another directly in the index. Expect: The comparison job repairs both within its stated time.
- **One bad document:** Send a bulk request in which one document breaks the index's field rules. Expect: The others are indexed, and the bad one is reported and kept.

## zulip/zulip
Team chat server, written in Python. A background process updates the full-text search column for messages in PostgreSQL. License: Apache-2.0.

**Limits of this example:** The search data lives in the same PostgreSQL table as the message, not in a separate engine. The index update and the removal of the log row therefore commit together, and no version check is needed. A separate index cannot do this. There is a repair command, but administrators run it by hand; it is not a scheduled comparison. It also misses rows whose search column is still empty, because its SQL comparison ignores NULL, and it does not cover the optional PGroonga index.

**Code and documents:**
- A trigger logs the message id in the same transaction as the insert or edit, and another sends a wake-up. https://github.com/zulip/zulip/blob/1759994e4382/zerver/migrations/0001_squashed_0569.py#L105-L114
- The worker locks log rows, recalculates from current message text, then deletes the log rows and commits once. https://github.com/zulip/zulip/blob/1759994e4382/puppet/zulip/files/postgresql/process_fts_updates#L67-L104
- The worker subscribes first, then handles older rows, so nothing is missed in between. It reconnects after database errors. https://github.com/zulip/zulip/blob/1759994e4382/puppet/zulip/files/postgresql/process_fts_updates#L249-L272
- The repair command recalculates every message and updates those whose stored value differs. Empty (NULL) values are not found. https://github.com/zulip/zulip/blob/1759994e4382/zerver/management/commands/audit_fts_indexes.py#L11-L23

**What the authors wrote** (the part after the quote is our reading):
- 2019-05-10 (commit): "it was unable to recover without doing some very expensive" After falling hundreds of thousands of messages behind, one huge catch-up step was itself the problem. Work was split into batches. https://github.com/zulip/zulip/commit/b7d50190b722
- 2019-08-21 (commit): "This allows process_fts_updates to recover if Postgres is restarted." The worker did not survive a database restart. Because waiting changes are in a table, reconnecting is enough to continue. https://github.com/zulip/zulip/commit/b2e1af90fc56
- 2020-07-13 (commit): "Upgrading the base OS's dictionary files can corrupt our FTS" The index became wrong although no message had changed. We read this as proof that a change log alone is not enough. https://github.com/zulip/zulip/commit/c231d88d9f5f
- 2025-05-19 (commit): "these wake-ups are necessary for correctness" The authors removed most empty wake-ups but kept those that cover a row arriving at the last moment. https://github.com/zulip/zulip/commit/eeb485f89447
- 2025-05-19 (commit): "We lock the `zerver_message` rows in ascending ID order, to prevent deadlocks." Batching gave at least a tenfold speedup, but updating many rows at once needs a fixed lock order. https://github.com/zulip/zulip/commit/09f1195fb557

## wikimedia/mediawiki-extensions-CirrusSearch
The search extension for MediaWiki, used on Wikipedia, written in PHP. GitHub holds a mirror; development happens on Wikimedia's Gerrit. License: GPL-2.0-or-later.

**Limits of this example:** There is no outbox. Jobs are queued late in the web request, so a crash after the database commit can lose one. A write is dropped after about five failed attempts. The comparison checker covers both cases. The check for a newer revision happens before the index write, not together with it, and may read a database replica. An extra version check exists only when Wikimedia's Elasticsearch plugin is enabled, and deletes carry no version. The repository no longer schedules the checker. It offers a script and an API, and something outside must run them. Commit messages say that Wikimedia itself moved to an external streaming updater, so do not assume that Wikipedia still uses the job path shown here.

**Code and documents:**
- A page change queues a refresh job. Direct edits get a different priority from indirect changes. https://github.com/wikimedia/mediawiki-extensions-CirrusSearch/blob/3557d8d6b346/includes/ChangeListener.php#L175-L194
- Each write attempt for a page checks again that the revision exists and is the latest. If not, the write is skipped. https://github.com/wikimedia/mediawiki-extensions-CirrusSearch/blob/3557d8d6b346/includes/BuildDocument/BuildDocument.php#L177-L213
- Failed writes are queued again with a delay, up to a limit, then logged and dropped. https://github.com/wikimedia/mediawiki-extensions-CirrusSearch/blob/3557d8d6b346/includes/Job/ElasticaWrite.php#L172-L201
- The checker finds pages missing from the index and documents whose page no longer exists. https://github.com/wikimedia/mediawiki-extensions-CirrusSearch/blob/3557d8d6b346/includes/Sanity/Checker.php#L194-L251
- The checker also finds documents older than the latest revision. https://github.com/wikimedia/mediawiki-extensions-CirrusSearch/blob/3557d8d6b346/includes/Sanity/Checker.php#L316-L330

**What the authors wrote** (the part after the quote is our reading):
- 2014-06-12 (commit): "Once it detects insanity it (mostly) just queues a job" The first checker was a manual script. Repairs used the normal update path instead of a second way to write documents. https://github.com/wikimedia/mediawiki-extensions-CirrusSearch/commit/ed59c43ee3cb
- 2016-08-29 (commit): "occasionally have out of date revisions in the search index" Bug reports suggested that some content in the index was outdated. A check that a document exists cannot see this, so the comparison began to include versions. https://github.com/wikimedia/mediawiki-extensions-CirrusSearch/commit/b3a38cd56aad
- 2019-11-07 (commit): "to not write the bulk content, potentially megabytes, to the job queue on each retry" The large page content is now loaded at each attempt; the smaller fields still travel in the job. The stated reason was queue size, not correctness. https://github.com/wikimedia/mediawiki-extensions-CirrusSearch/commit/77592f4c2e72
- 2019-11-07 (commit): "The wikidata results are now augmented by the sql database" The authors removed special instant indexing. Reading very new items from the database was simpler than making the index immediate. https://github.com/wikimedia/mediawiki-extensions-CirrusSearch/commit/26339202a125
- 2023-08-17 (commit): "or even before the initial change is commited to the database" Jobs could start before the change they describe was visible. The authors say that the later push limits this but does not remove it. https://github.com/wikimedia/mediawiki-extensions-CirrusSearch/commit/cd3605a8ff96

## debezium/debezium
Change data capture platform, written in Java. It reads database logs and sends row changes to systems such as Kafka. License: Apache-2.0.

**Limits of this example:** Debezium covers only the database side. It does not write search documents, so the consumer must still upsert by id, compare versions, and handle deletes. After a crash it can send the same change again. Its solution for mixing a rebuild with live changes needs a key for each table, and the default form writes marker rows to a table in the source database.

**Code and documents:**
- PostgreSQL may discard its log only up to the position that Debezium has committed. https://github.com/debezium/debezium/blob/8ca8b7a5ddf6/debezium-connector-postgres/src/main/java/io/debezium/connector/postgresql/PostgresStreamingChangeEventSource.java#L697-L731
- During a snapshot, each live change is compared with the snapshot rows still in memory. https://github.com/debezium/debezium/blob/8ca8b7a5ddf6/debezium-connector-common/src/main/java/io/debezium/pipeline/source/snapshot/incremental/SignalBasedIncrementalSnapshotChangeEventSource.java#L98-L110
- A snapshot row is thrown away if a live change for the same key arrived. Only the remaining rows are sent. https://github.com/debezium/debezium/blob/8ca8b7a5ddf6/debezium-connector-common/src/main/java/io/debezium/pipeline/source/snapshot/incremental/AbstractIncrementalSnapshotChangeEventSource.java#L175-L211

**What the authors wrote** (the part after the quote is our reading):
- 2021-05-06 (commit): "First prototype of incremental snapshotting" This added snapshots that run in pieces beside live streaming. Neither the message nor pull request 2336 gives a reason; we infer that long, blocking snapshots were the problem. https://github.com/debezium/debezium/commit/a52c536a6872
- 2022-06-16 (pull request, merged): "kept skipping messages for 22 hours while committing offset" A wrong "already processed" decision silently lost data while progress looked normal. Monitoring position alone would not show it. https://github.com/debezium/debezium/pull/3620
- 2026-06-15 (pull request, merged): "causing the connector to mark the LSN as fully processed after the first event" Several changes can share one log position. The saved progress had to count events within a position to restart correctly. https://github.com/debezium/debezium/pull/7531

## Lessons
- Put waiting changes in a table and use notifications only as a wake-up. Zulip can then recover from any restart.
- Prefer to queue "refresh this id", not the whole document. Zulip logs only the id. CirrusSearch moved large content out of its write jobs.
- Plan for repair from the start, and test the repair tool too. Zulip and CirrusSearch both compare the index with the source, but Zulip's query skips empty values.
- Compare versions, not only existence. CirrusSearch added this after reports of outdated results.
- A progress marker can be wrong while everything looks healthy. Debezium lost data this way more than once.
- During a rebuild, a live change must win over a row read earlier (Debezium).
- If users must see their own change at once, read it from the database. Wikidata did this, and special instant indexing was removed.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/keep-search-in-sync-with-the-database/
