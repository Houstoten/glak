# Choose how application data reaches a warehouse for reports

Get application data to the place where reports run. Reports are fresh enough and correct after deletes and late changes, and they do not slow down or stop the application.

## In short

**Usual way:** Most teams first run reports on the application database or on a replica. When they add a warehouse, the common start is a scheduled load every hour or night, often with a ready connector instead of their own code. We are fairly sure that scheduled loads are the normal start, but found no survey that counts them. You need change data capture or events when reports must show deletes, every change, or data from the last minutes.

**Choices:**
- Stay on the application database, or read from a replica. Fits when: The data comes from one application and the reports are few and known. Good indexes, a summary table, or a read-only copy (replica) with a time limit for queries are enough.
- Batch export on a schedule. Fits when: Data that is an hour or a day old is acceptable. Every table has a reliable "changed at" column, or is small enough to copy in full. This is a good first step. Try a ready-made connector, open source or bought, before you write your own export.
- Change data capture (CDC), which reads the database's own change log. Fits when: You need deletes, every change, or a delay of minutes, and somebody can watch the pipeline each day.
- Stream business events that the application publishes. Fits when: Reports ask what happened, such as "lesson completed", several systems use the same events, or current data is needed all the time.

**Traps:**
- **Running a load again does not change a correct result.** Without idempotent-operations, a retry after a timeout counts the same orders twice.
- **Progress is confirmed only after the data is stored safely.** Without checkpointing in this order, a crash between the two steps loses changes, and the source no longer has them.
- **A problem in the warehouse does not stop the application.** Without a limit on the replication slot, a report system that is down for a weekend can fill the disk of the main database.
- **Missing or old data is noticed before someone uses the report.** Without reconciliation, a pipeline can show success for weeks while some rows are missing.

**Try first:** Load the same period twice, and stop the first run halfway. Expect: Row counts and totals equal the source.

**Sources:**
- BigQuery documentation, loading data: "If your source data changes infrequently, or you don't need continuously updated results, load jobs can be a less expensive, less resource-intensive way to load your data into BigQuery." https://docs.cloud.google.com/bigquery/docs/loading-data
- incident.io, a product for handling incidents, with ten people at that time, 2022: The team bought ready connectors that copy its PostgreSQL database and other tools into BigQuery on a schedule. The author had built such exports before and had incidents with them. It took two weeks, and he thought the bill of the main connector was about 100 dollars a month. https://incident.io/blog/data-stack
- PostHog/posthog: Scheduled batch exports out of its event store. For copying PostgreSQL databases it added CDC next to scheduled queries. https://github.com/PostHog/posthog/blob/91bf421c3992/products/batch_exports/backend/temporal/sql/events.py#L47-L53
- openedx/tutor-contrib-aspects: Learning events streamed to ClickHouse, plus copies of selected application tables. https://github.com/openedx/tutor-contrib-aspects/blob/45ecd083490c/src/tutoraspects/templates/aspects/apps/vector/partials/common-post.toml#L85-L101
- calcom/cal.diy: Reports stayed in the application's PostgreSQL database, with a prepared table and an optional second database address for reading. https://github.com/calcom/cal.diy/blob/f86767c125a0/packages/features/insights/services/InsightsBookingBaseService.ts#L165-L175

## Choices
- **Stay on the application database, or read from a replica.** Fits when: The data comes from one application and the reports are few and known. Good indexes, a summary table, or a read-only copy (replica) with a time limit for queries are enough. Costs: Heavy reports compete with users on the main database. A replica can lag, and long queries on it can be cancelled or can delay it. Summary tables need their own backfill and repair, and joining data from other systems stays difficult.
- **Batch export on a schedule.** Fits when: Data that is an hour or a day old is acceptable. Every table has a reliable "changed at" column, or is small enough to copy in full. This is a good first step. Try a ready-made connector, open source or bought, before you write your own export. Costs: It does not see deleted rows, or states between two runs, unless you add a delete marker or compare full copies. A row that is committed late can be missed, so each run must read an overlapping period again.
- **Change data capture (CDC), which reads the database's own change log.** Fits when: You need deletes, every change, or a delay of minutes, and somebody can watch the pipeline each day. Costs: The source keeps its log until the reader confirms it. A stopped reader can fill the source disk, or lose its place and need a new full copy. The warehouse also depends on your internal table structure.
- **Stream business events that the application publishes.** Fits when: Reports ask what happened, such as "lesson completed", several systems use the same events, or current data is needed all the time. Costs: Each event must be designed, versioned and sent. Events can arrive twice or in the wrong order, and a bug leaves gaps. Data from before the first event needs a separate load.

## What most teams do
Most teams first run reports on the application database or on a replica. When they add a warehouse, the common start is a scheduled load every hour or night, often with a ready connector instead of their own code. We are fairly sure that scheduled loads are the normal start, but found no survey that counts them. You need change data capture or events when reports must show deletes, every change, or data from the last minutes.

**The examples below:** Cal.com follows the usual first step and keeps reports in PostgreSQL. PostHog is special because moving data is part of its product. Aspects streams learning events because its platform already produces them.
- BigQuery documentation, loading data (official docs): "If your source data changes infrequently, or you don't need continuously updated results, load jobs can be a less expensive, less resource-intensive way to load your data into BigQuery." A large warehouse recommends scheduled loads when reports do not need current data. https://docs.cloud.google.com/bigquery/docs/loading-data
- Amazon RDS User Guide, read replicas (official docs): "Business reporting or data warehousing scenarios where you might want business reporting queries to run against a read replica, rather than your production DB instance." Reports on a replica are a standard use, before any warehouse exists. https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html
- Azure Data Factory documentation, incremental copy (official docs): "The delta loading solution loads the changed data between an old watermark and a new watermark." Loading rows by their last changed time or a growing key is a documented standard method. https://learn.microsoft.com/en-us/azure/data-factory/tutorial-incremental-copy-overview

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **incident.io, a product for handling incidents, with ten people at that time, 2022:** The team bought ready connectors that copy its PostgreSQL database and other tools into BigQuery on a schedule. The author had built such exports before and had incidents with them. It took two weeks, and he thought the bill of the main connector was about 100 dollars a month. "From experience then, believe me when I say you don’t want to build these." **For you:** For a small company a ready connector with scheduled loads is a good first step. Check the price again, because it grows with your data. https://incident.io/blog/data-stack
- **Shopify, a platform for online shops, 2021:** Shopify copied changed rows with scheduled queries on the column updated_at. The copy missed deleted rows and rows whose time was not updated, and it was at least an hour old. It moved to reading the change log of the database. New problems were first copies that take hours and readers that break when a table changes. "Query-based capture will miss all hard-deletes, resulting in the absence of deletions in the data lake." **For you:** Scheduled queries served Shopify for years, so begin there, but mark deleted rows and always update the time column. Move to the change log only when a report needs it. https://shopify.engineering/capturing-every-change-shopify-sharded-monolith

## Patterns in it
- [ETL (Extract-Transform-Load)](patterns/etl.md): Copies data in repeatable steps, with a fixed time range for each run.
- [Change Data Capture (CDC)](patterns/change-data-capture.md): Reads inserts, updates and deletes from the database log.
- [Streaming Pipeline](patterns/streaming-pipeline.md): Moves events continuously, with a buffer for times when the warehouse is down.
- [Outbox Pattern](patterns/outbox.md): Saves an event in the same transaction as the data change, so neither exists without the other.
- [Idempotent Operations](patterns/idempotent-operations.md): Makes a repeated load give the same rows, by merging on a key and a version.
- [Checkpointing](patterns/checkpointing.md): Records progress only after the data is safely stored.
- [Snapshot Then Subscribe](patterns/snapshot-then-subscribe.md): Joins the first full copy and the later changes without a gap.
- [Reconciliation](patterns/reconciliation.md): Compares counts and totals between source and warehouse, and reports missing rows.
- [Read Replica](patterns/read-replica.md): Runs reports on a copy, away from user requests.
- [Data Warehouse](patterns/data-warehouse.md): The separate reporting database that receives the application's data. The page compares the ways to fill it.
- [Denormalization](patterns/denormalization.md): In the Cal.com example, a prepared table with copied booking data makes reports fast inside the application's own database.
- [ELT (Extract, Load, Transform)](patterns/elt.md): Raw rows are loaded into a staging table first and are then merged into the final table inside the warehouse.
- [Upsert](patterns/upsert.md): Merges loaded rows into the final table by key. In the PostHog example, a row is replaced only by a newer version when a version column is set.
- [Write-Ahead Log](patterns/write-ahead-log.md): Change data capture reads the log of the source database. If the reader is slow, the log grows on the source, so the page buffers changes in files.

## Related pages
- [Build pipeline steps that can run again and fill in past days](build-pipeline-steps-that-can-run-again.md)
- [Keep a search index in step with the database without losing or reversing changes](keep-search-in-sync-with-the-database.md)
- [Show reports and dashboards without slowing the live application](reports-without-slowing-the-live-app.md)
- [Keep all data in one relational database, or move some of it to a different kind of store](choose-where-to-store-data.md)

## How it fits together
Our summary, not evidence.
1. Write down who uses each report, which decision it supports, and how old the data may be. Choose the simplest option that meets this. Different tables can use different options.
2. List the columns that reports need. Leave out or replace personal data before it leaves the application, and set how long the warehouse keeps it.
3. Load raw data into a staging table first. Then merge it into the final table by primary key, and accept only a newer version. The version must come from the source, not from the time of loading.
4. Carry deletes as rows with a delete marker. Decide which reports hide them. A legal request for deletion must really remove the data, also from raw files and backups according to your policy.
5. For batch runs, choose the period by the time a row was stored or changed, not by the time of the business event. Read some extra time before the period to catch late rows.
6. For CDC in PostgreSQL, limit how much log a replication slot may keep (max_slot_wal_keep_size), and alert long before that limit. A replication slot is the database's bookmark for one reader. Plan the new full copy that a lost slot needs, and test whether the slot survives a switch to the standby database.
7. Define what happens to a new, renamed or removed column and to a changed type. Stop that table with an alert. Do not load wrong values silently.
8. Use the same code for normal runs, reruns and backfills. Limit the speed of a backfill and read from a replica where possible.
9. Compare row counts and important totals each day, and show the age of the data on each report.
10. Count the whole cost. Include storage, warehouse queries, full reloads, the connector, and the hours of the person who repairs it.

## What must stay true
- **Running a load again does not change a correct result.** Without idempotent-operations, a retry after a timeout counts the same orders twice.
- **Progress is confirmed only after the data is stored safely.** Without checkpointing in this order, a crash between the two steps loses changes, and the source no longer has them.
- **A problem in the warehouse does not stop the application.** Without a limit on the replication slot, a report system that is down for a weekend can fill the disk of the main database.
- **Missing or old data is noticed before someone uses the report.** Without reconciliation, a pipeline can show success for weeks while some rows are missing.
- **Personal data in the warehouse has an owner, a purpose and an end date.** Without rules at the export, a deleted user continues to exist in copies that the application does not know about.

## Tests worth having
- **Run twice:** Load the same period twice, and stop the first run halfway. Expect: Row counts and totals equal the source.
- **Late, changed and deleted rows:** Commit a row with an old event date after its period was exported. Change a second row and delete a third. Expect: All three changes are in the warehouse within the promised time.
- **Reader stopped:** On a test copy, stop the CDC reader while the application writes, until the log limit is reached. Expect: An alert comes early. The application continues, and the full copy procedure restores correct data.
- **Large transaction:** Change a million rows in one transaction and stop the reader in the middle. Expect: After the restart every change is present.
- **Changed table:** Add, rename and remove a column and change a type while loading continues. Expect: The change is handled, or that table stops with a clear alert. Empty values do not replace real ones.
- **Deleted person:** Delete a user in the application, then search all warehouse tables and raw files for the name, email and id. Expect: The data is gone within the promised time. A later backfill does not bring it back.

## PostHog/posthog
PostHog, a product analytics application. It exports its events to customers' warehouses and copies customers' databases into its own. License: MIT, except for the ee directory.

**Chose:** Scheduled batch exports out of its event store. For copying PostgreSQL databases it added CDC next to scheduled queries.

**Limits of this example:** Moving data is part of the product, so it needs far more code than one application's reports. Its batch exports read an analytics database (ClickHouse), not an ordinary application database. The changes describe failures and fixes, but give no comparison of total cost. We read the code and did not run it.

**Code and documents:**
- The export selects rows by the time they arrived, and accepts event dates some days before the period. An event older than that is outside this query. https://github.com/PostHog/posthog/blob/91bf421c3992/products/batch_exports/backend/temporal/sql/events.py#L47-L53
- A merge from a staging table. When a version column is set, a row is replaced only by a newer version. https://github.com/PostHog/posthog/blob/91bf421c3992/products/batch_exports/backend/temporal/destinations/snowflake_batch_export.py#L1321-L1357
- Why CDC progress moves only to the end of a transaction that was read completely. https://github.com/PostHog/posthog/blob/91bf421c3992/products/warehouse_sources/backend/temporal/data_imports/cdc/activities.py#L1049-L1060
- PostgreSQL does not send large values that did not change. The reader must not treat them as empty. https://github.com/PostHog/posthog/blob/91bf421c3992/products/warehouse_sources/backend/temporal/data_imports/sources/postgres/cdc/decoder.py#L652-L657
- Changes are first written to files, so a slow warehouse load does not keep the log (WAL) on the source. https://github.com/PostHog/posthog/blob/91bf421c3992/docs/internal/cdc-buffered-ingress-runbook.md#L7-L13

**What the authors wrote** (the part after the quote is our reading):
- 2026-04-09 (pull request, merged): "misses deletes, doesn't track change history, and introduces latency" The author's reason for adding CDC to a product that already copied tables with scheduled queries. https://github.com/PostHog/posthog/pull/53253
- 2026-06-15 (pull request, merged): "WAL accumulates on the customer's database until Postgres invalidates the replication slot" What happens to the source when loading stops. Recovery needs a new full copy, and the change history has a gap. https://github.com/PostHog/posthog/pull/63133
- 2026-07-22 (pull request, merged): "This is silent data corruption, not a crash." A fault that no error message showed. This is a reason to compare the data itself, not only the status of the job. https://github.com/PostHog/posthog/pull/72435
- 2026-03-16 (pull request, merged): "produces incorrect data intervals during DST transitions" Batch periods were wrong when summer time began or ended. Calculate the start and end of a day with its time zone. https://github.com/PostHog/posthog/pull/50367

## openedx/tutor-contrib-aspects
Aspects, the analytics system for the Open edX learning platform. License: Apache-2.0.

**Chose:** Learning events streamed to ClickHouse, plus copies of selected application tables.

**Limits of this example:** This repository contains the installation and database setup. Much of the event code is in other repositories that we do not cite. Duplicates can need a separate clean-up after a backfill. The project gives no measurements for its statements about speed in the cited places.

**Code and documents:**
- Events wait in a disk buffer of limited size when ClickHouse is slow. When it is full, the pipeline waits. It does not drop events at this step. https://github.com/openedx/tutor-contrib-aspects/blob/45ecd083490c/src/tutoraspects/templates/aspects/apps/vector/partials/common-post.toml#L85-L101
- Personal data (PII) is off by default. Turning it on needs a backfill, and turning it off empties the listed tables. An optional file store keeps events for recovery. https://github.com/openedx/tutor-contrib-aspects/blob/45ecd083490c/README.rst#L121-L139
- Removing duplicates after a backfill is a separate and heavy step. https://github.com/openedx/tutor-contrib-aspects/blob/45ecd083490c/README.rst#L200-L214
- One table received usernames even with personal data turned off, and deleting a user did not remove them. The fix drops the table and loads it again without names. https://github.com/openedx/tutor-contrib-aspects/blob/45ecd083490c/src/tutoraspects/templates/aspects/apps/aspects/migrations/alembic/versions/0046_course_enrollment_actor_id.py#L17-L34

**What the authors wrote** (the part after the quote is our reading):
- 2024-06-03 (commit): "single event delivery performs very poorly" Even the stream sends events in small groups. The author accepted a delay of about five seconds on quiet sites. https://github.com/openedx/tutor-contrib-aspects/commit/deabdd5ff928
- 2026-12-10 (commit): "BREAKING CHANGE: migration 0046 recreates event_sink.course_enrollment without" Removing personal data later was a breaking change that needed a full reload. Choosing the columns early is cheaper. https://github.com/openedx/tutor-contrib-aspects/commit/dd16e02ea836

## calcom/cal.diy
The Cal.com appointment scheduler. The links show the code of March 2026, before the reports page was removed from this open-source edition. License: AGPL-3.0 outside the ee directories at the linked version.

**Chose:** Reports stayed in the application's PostgreSQL database, with a prepared table and an optional second database address for reading.

**Limits of this example:** The prepared table is updated by triggers, which are small programs in the database that run on each change. If one fails, it only writes a warning, so the table can become wrong. The query plans in the change were measured on almost no matching rows and do not prove a gain on real data.

**Code and documents:**
- A report query that reads the prepared data in the same type of database. https://github.com/calcom/cal.diy/blob/f86767c125a0/packages/features/insights/services/InsightsBookingBaseService.ts#L165-L175
- Reports can use another database address. Without it they use the main database. https://github.com/calcom/cal.diy/blob/f86767c125a0/packages/prisma/index.ts#L85-L91
- A failed update of the report table does not stop the booking, but leaves only a warning. https://github.com/calcom/cal.diy/blob/f86767c125a0/packages/prisma/migrations/20250502130843_setup_triggers_for_booking_denormalized/migration.sql#L75-L86

**What the authors wrote** (the part after the quote is our reading):
- 2025-05-06 (pull request, merged): "The cons are it takes more storage (because we're duplicating the data)" The authors accepted more storage and extra work on each write to avoid slow joins. They planned to fill the table in small parts. https://github.com/calcom/cal.diy/pull/20947

## Lessons
- Start with the application database or a replica, then a batch export. Move to CDC or events when a named report needs deletes, history or fresher data.
- Batch export moves the difficulty into late rows and deletes. CDC moves it into the source database and daily operation. Events move it into every place that must send one.
- The most expensive faults in these projects were silent. Compare the data between source and warehouse from the first day.
- Personal data rules must cover each table. In Aspects one table was outside the setting that should have protected users.
- Reruns and backfills are normal work, not exceptions. All three projects needed code for them.

## What this does not show
We found no project that measured the total cost of these options on the same data, so the order of cost is our judgement. No example exports an ordinary application database with a nightly batch only. The advice about replicas, slot limits and legal deletion is general and is not proved by these projects. Aspects does not state in the linked places why it chose events over CDC, and Cal.com does not say why it did not use a warehouse. Check the current price and limits of your warehouse and connector.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/move-app-data-to-a-warehouse/
