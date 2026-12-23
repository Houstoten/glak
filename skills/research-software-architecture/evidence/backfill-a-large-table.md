# Fill or copy a large live table safely

Populate a new column or a new copy of a table for all existing rows while users keep reading and writing, without overloading the database, losing changes or starting again after each crash.

## In short

**Usual way:** Most teams write a small script or a data migration that updates rows in batches, limited to rows that are still empty, and run it once. Rails and Django both describe this, so we are fairly sure. For a new column in the same table, a stored position and log capture are usually not needed. You need more when the job runs for hours, slows down replicas, or copies rows to another table while they change.

**Simpler option:** Run one UPDATE limited to rows that still need the value, in a single short transaction. For somewhat larger tables, loop over primary-key ranges with that same condition and a pause between batches. The condition makes it repeatable, so no stored position is needed.

**Too much when:** The table is small enough to update in one short transaction. Measure this on production-sized data. The value can be computed when read, or filled the next time each row is written.

**Traps:**
- **Every row that existed at the start is visited, and each batch touches a bounded number of rows.** Without cursor-based-pagination, OFFSET pages shift when rows are deleted, and late pages get slower. Users see some records without the new value, and slow pages while the job runs.
- **A batch that runs again never duplicates a row or replaces newer data.** Without idempotent-operations, a retry after an unclear commit writes an old copy over a fresh edit. Users see their change revert.
- **Every change made while the job runs reaches the target.** Without dual-write or change-data-capture, edits to rows already copied stay only in the source. Users see old values after the switch.
- **The job slows down before users notice it.** Without backpressure, batches arrive faster than replicas can apply them. Users who read from replicas see stale data or errors.

**Try first:** Kill the job before the batch write, after the write but before the position is saved, and after both. Restart each time. Expect: The final target equals the target of a run without interruption.

**Sources:**
- Django documentation, writing migrations: "Here's an example of a non-atomic data migration that updates a large table in smaller batches" https://docs.djangoproject.com/en/5.2/howto/writing-migrations/
- Photoroom, a photo editing app with about 10 TB of data, 2026: A backfill wrote faster than a small reporting replica could follow. The main database kept its change log for that replica, and the log grew from about 5 GB to 31.7 TB. The team paused the job and enlarged the replica some days before the disk limit. The larger disk could not simply be made small again. https://www.photoroom.com/inside-photoroom/how-a-read-replica-almost-took-down-its-primary-database
- github/gh-ost: The next range starts at the last unique key and has a limited size. The offset counts only inside that chunk. https://github.com/github/gh-ost/blob/6ad56a2e4c37/go/logic/applier.go#L1697-L1751
- vitessio/vitess: The job reads its saved position, catches up on live changes, then copies more rows, and repeats. https://github.com/vitessio/vitess/blob/9d22e33575ef/go/vt/vttablet/tabletmanager/vreplication/vcopier.go#L280-L326
- wikimedia/mediawiki: The table is walked in page-id ranges up to a maximum recorded at the start. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/maintenance/migrateLinksTable.php#L74-L95

## Fits when
- The table is too large to update in one transaction without long locks or replica lag.
- Live traffic changes rows while the job runs.
- The job will run long enough that a deploy, failover or crash during it is likely.

## Too much when
- The table is small enough to update in one short transaction. Measure this on production-sized data.
- The value can be computed when read, or filled the next time each row is written.
- Writers can be stopped for the whole copy.

## Simpler option
Run one UPDATE limited to rows that still need the value, in a single short transaction. For somewhat larger tables, loop over primary-key ranges with that same condition and a pause between batches. The condition makes it repeatable, so no stored position is needed.

## What most teams do
Most teams write a small script or a data migration that updates rows in batches, limited to rows that are still empty, and run it once. Rails and Django both describe this, so we are fairly sure. For a new column in the same table, a stored position and log capture are usually not needed. You need more when the job runs for hours, slows down replicas, or copies rows to another table while they change.

**The examples below:** MediaWiki's script is closest to the usual way, because it walks through the table and fills only empty values. gh-ost and Vitess are general tools for very large MySQL systems, and an ordinary team would use such a tool, not build one.
- Django documentation, writing migrations (official docs): "Here's an example of a non-atomic data migration that updates a large table in smaller batches" A loop over small batches of empty rows is the documented way to fill a large table. https://docs.djangoproject.com/en/5.2/howto/writing-migrations/
- Rails Guides, data migrations (official docs): "In Rails, it is generally not advised to perform data migrations using migration files." Rails advises keeping the filling of data apart from schema changes and names a gem for such tasks. Django allows both in migrations, so frameworks differ here. https://guides.rubyonrails.org/active_record_migrations.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Photoroom, a photo editing app with about 10 TB of data, 2026:** A backfill wrote faster than a small reporting replica could follow. The main database kept its change log for that replica, and the log grew from about 5 GB to 31.7 TB. The team paused the job and enlarged the replica some days before the disk limit. The larger disk could not simply be made small again. "a backfill needs to be safe for the whole replication path, not just the database receiving its writes" **For you:** Between batches, check the size of the kept change log and the free disk space, not only the delay of the replicas. Include replicas that only reports use. https://www.photoroom.com/inside-photoroom/how-a-read-replica-almost-took-down-its-primary-database
- **Notion, a notes and documents product, a small team at that time, 2021:** Notion copied its main tables into new databases while people worked. New writes went through a log table, and old rows were copied in around three days. Different people wrote the copy and the check. The check compared random ranges, because reading everything was too expensive. "Any backfill worth its salt should compare record versions before writing old data, skipping records with more recent updates." **For you:** Let another person write the check, so that one wrong idea is not in both. Start before the database is overloaded, because later the job itself is a danger. https://www.notion.com/blog/sharding-postgres-at-notion

## Patterns in it
- [Cursor-Based Pagination](patterns/cursor-based-pagination.md): Walk the table by ranges of an indexed unique key, so each batch is small and no existing row is skipped.
- [Idempotent Operations](patterns/idempotent-operations.md): Make a repeated batch harmless and stop it from replacing a newer value written by live traffic.
- [Dual Write](patterns/dual-write.md) (optional): Make live writers fill the new column or table before the job starts, so new and changed rows are covered. Change data capture can do this job instead. Needed when you copy into another table or store. For a new column in the same table, let the application write it first and then fill the empty rows in batches.
- [Backpressure](patterns/backpressure.md): Check replica lag and database load between batches, and pause until they recover.
- [Reconciliation](patterns/reconciliation.md) (optional): Prove that no row is missing or different before anything depends on the result. Needed when you copy into another table or store. For a new column, counting the rows that are still empty is enough.
- [Change Data Capture (CDC)](patterns/change-data-capture.md) (optional): Replay row changes from the database log when you cannot change every writer. It replaces dual-write.
- [Checkpointing](patterns/checkpointing.md) (optional): Store the last finished position so a restart continues from there. Optional when a rescan is cheap; if used, it must never claim work that is not committed.
- [Retry](patterns/retry.md) (optional): Repeat a batch after a deadlock or timeout, with a limit, then stop and report.
- [Pessimistic Locking](patterns/pessimistic-locking.md) (optional): Hold the source rows still while a batch copies them, so an edit or delete cannot fall between the read and the write. Not needed when the batch reads a consistent snapshot and replays the log from that point, as Vitess does.
- [Distributed Lock](patterns/distributed-lock.md) (optional): Stop two copies of the job from working on the same table.

## Related pages
- [Accept webhooks from another company without losing, faking or repeating them](receive-webhooks-safely.md)
- [Change a live database schema without stopping the application](zero-downtime-schema-change.md)
- [Choose how application data reaches a warehouse for reports](move-app-data-to-a-warehouse.md)
- [Build pipeline steps that can run again and fill in past days](build-pipeline-steps-that-can-run-again.md)

## How it fits together
Our summary, not evidence.
1. Create the target column or table.
2. Cover live changes first, by dual writes from every writer or by starting log capture. Confirm that it works, and wait until every process and transaction that began before it has ended. They can still commit rows that neither the live path nor the copy sees.
3. Record the highest key at the start. Rows above it are covered by the live path.
4. Select the next range by key, not by OFFSET. Read and write it in one short transaction with the source rows locked, only where the target is empty or missing. Otherwise a row changed or deleted between the read and the write is copied in its old form.
5. If you store a position, commit it in the same transaction as the rows. If that is impossible, save it only after the rows are committed.
6. Between batches, check replica lag and load. Pause when over the limit, and also when the check itself fails. Watch the free disk space on the main database too, because it keeps its change log for a replica that falls behind.
7. After a limited number of retries, stop and record the failed range. Do not skip it silently.
8. When the last range is done, count or compare source and target, repair differences, and only then mark the job complete.
9. Let readers use the new data only after that mark.

## What must stay true
- **Every row that existed at the start is visited, and each batch touches a bounded number of rows.** Without cursor-based-pagination, OFFSET pages shift when rows are deleted, and late pages get slower. Users see some records without the new value, and slow pages while the job runs.
- **A batch that runs again never duplicates a row or replaces newer data.** Without idempotent-operations, a retry after an unclear commit writes an old copy over a fresh edit. Users see their change revert.
- **Every change made while the job runs reaches the target.** Without dual-write or change-data-capture, edits to rows already copied stay only in the source. Users see old values after the switch.
- **The job slows down before users notice it.** Without backpressure, batches arrive faster than replicas can apply them. Users who read from replicas see stale data or errors.
- **If a position is stored, it is never ahead of the data that is committed.** If checkpointing saves the position separately and too early, a restart skips changes that were read but not applied. The job reports success and users later find missing or stale rows.
- **Complete means checked, not only that the loop ended.** Without reconciliation, skipped or rejected rows stay unnoticed until the old data is dropped. Users then see permanent loss.

## Tests worth having
- **Kill at every point:** Kill the job before the batch write, after the write but before the position is saved, and after both. Restart each time. Expect: The final target equals the target of a run without interruption.
- **Edit rows during the copy:** While the job runs, update, delete and insert rows below, inside and above the current range. Expect: Source and target match at the end. Deleted rows do not come back.
- **Large transaction during a checkpoint:** Commit one transaction that changes many thousands of rows, save a position while it is partly applied, kill the job, and resume. Expect: Every row of the transaction is applied.
- **Changes while the job is stopped:** Stop the job, change rows it has already copied, then resume. Expect: Those changes reach the target.
- **Replica lag:** Delay a replica beyond the limit. Separately, make the lag check return an error. Expect: The job pauses in both cases and continues after recovery.
- **New unique index with duplicates:** Backfill into a table with a new unique index, and insert two live rows that conflict on it. Expect: The job stops with a clear error. It does not delete or silently drop a row.
- **Two runners:** Start the job twice. Expect: The second one refuses to start, or both finish with correct data.

## github/gh-ost
GitHub's tool for changing large MySQL tables in production. It copies rows to a new "ghost" table, replays changes from the binary log, then swaps the tables. License: MIT.

**Limits of this example:** The position is saved on a timer, separately from the row writes, so correctness depends on careful ordering. Two data-loss bugs on resume were fixed in 2026 (PR 1684 and issue 1793). Another, issue 1781, about resuming in the middle of a large transaction, was still open when checked, and the project's resume guide warns about it. Checkpoints are off unless requested. An ordinary run does not compare the two tables before the swap in the code we read. Duplicate-key warnings stop the job only with --panic-on-warnings. Without it, a live row that conflicts on a new unique index is left out without an error.

**Code and documents:**
- The next range starts at the last unique key and has a limited size. The offset counts only inside that chunk. https://github.com/github/gh-ost/blob/6ad56a2e4c37/go/logic/applier.go#L1697-L1751
- One loop does both kinds of write. It checks the throttle first, applies live changes before copying old rows, and can sleep in proportion to copy time. https://github.com/github/gh-ost/blob/6ad56a2e4c37/go/logic/migrator.go#L3264-L3316
- The job pauses on lag, on load, on an external signal, and also when a control replica's lag cannot be read. https://github.com/github/gh-ost/blob/6ad56a2e4c37/go/logic/throttler.go#L89-L123
- A checkpoint waits until the applier reports that it has reached the recorded log position. That report can come after only part of a large transaction (issue 1781). https://github.com/github/gh-ost/blob/6ad56a2e4c37/go/logic/migrator.go#L3086-L3120
- The fix for heartbeats. They now pass through the same queue as changes, so they cannot move the position past changes still waiting there. https://github.com/github/gh-ost/blob/6ad56a2e4c37/go/logic/migrator.go#L354-L380

**What the authors wrote** (the part after the quote is our reading):
- 2016-04-08 (commit): "row copy and row events are now handled by a single routine which prioritizes events over rowcopy" From the first weeks, live changes took priority over old rows. We read this as a way to stop the change backlog from growing while the copy runs. https://github.com/github/gh-ost/commit/75f68c075275
- 2025-10-13 (pull request, merged): "DML event application is idempotent at the row level." Resume was added nine years later. The authors argued that it was safe because both copying and replaying can be repeated. https://github.com/github/gh-ost/pull/1595
- 2026-02-28 (pull request, merged): "**Replace `REPLACE` with `INSERT IGNORE` + Warning Detection**" REPLACE made replay repeatable, but it also deleted other rows that conflicted on a new unique index. Repeatable is not the same as harmless. https://github.com/github/gh-ost/pull/1633
- 2026-05-20 (pull request, merged): "could persist a checkpoint whose `LastTrxCoords` was ahead of what was actually applied" A heartbeat moved the reported position before queued changes were applied. The fix sends the heartbeat through the same queue. https://github.com/github/gh-ost/pull/1684
- 2026-10-30 (issue): "silently lose changes read before the DML listener is registered" On resume, the log reader started a moment before anything listened for the table, so changes read in that gap were lost. PR 1794 fixed it by registering the listener first. The pinned code has the fix. https://github.com/github/gh-ost/issues/1793
- 2026-10-05 (issue): "a checkpoint can be written while a multi-row transaction is only partly applied to the" Another way for the position to run ahead. The pinned code still updates the position after each batch, and the project's own resume guide at that commit gives the same warning and cites this issue. We did not run the reproduction. https://github.com/github/gh-ost/issues/1781

## vitessio/vitess
The database clustering system for MySQL, a graduated CNCF project. Its VReplication component copies tables between shards or keyspaces while they are in use. License: Apache-2.0.

**Limits of this example:** It reads a consistent snapshot and the database log, which most application backfills cannot do. Comparing source and target is a separate operator command (VDiff), not a step that the copy itself requires. The optional atomic copy mode does not save a position and so cannot resume in the same way.

**Code and documents:**
- The job reads its saved position, catches up on live changes, then copies more rows, and repeats. https://github.com/vitessio/vitess/blob/9d22e33575ef/go/vt/vttablet/tabletmanager/vreplication/vcopier.go#L280-L326
- Rows are inserted, then the position, then one commit covers both. A crash cannot separate them. https://github.com/vitessio/vitess/blob/9d22e33575ef/go/vt/vttablet/tabletmanager/vreplication/vcopier.go#L1186-L1231
- Live changes are applied only to the part already copied. Later rows arrive with the copy. https://github.com/vitessio/vitess/blob/9d22e33575ef/go/vt/vttablet/tabletmanager/vreplication/table_plan_builder.go#L125-L155
- Each packet of rows waits for the throttler. https://github.com/vitessio/vitess/blob/9d22e33575ef/go/vt/vttablet/tabletmanager/vreplication/vcopier.go#L490-L505

**What the authors wrote** (the part after the quote is our reading):
- 2019-04-07 (pull request, merged): "goes back and forth between copying and replicating, until all copy is done" The first version already alternated between the two. The design issue it names (4604) gives the reason. With one long copy, the final catch-up may take too long because too many changes have collected. https://github.com/vitessio/vitess/pull/4791
- 2021-01-24 (issue): "introduce throttling in VReplication to avoid overwhelming the databases with reads/writes" Throttling came almost two years after the first copy code. The same issue says that writes should slow down when they cause replication lag on the target. PR 7364 added this for the target side. https://github.com/vitessio/vitess/issues/7362
- 2022-07-25 (pull request, merged): "the commits of those transactions are still serialized in order" Inserts became parallel for speed, but commit order was kept so the saved position still means that everything before it is done. https://github.com/vitessio/vitess/pull/10828
- 2022-10-06 (pull request, merged): "each transaction in MySQL replication on the target keyspace had overlapping write sets and could not be executed in parallel" Updating one position row in every batch made replicas apply batches one at a time. The fix inserts a new position row per batch and deletes old ones later. https://github.com/vitessio/vitess/pull/11451

## wikimedia/mediawiki
The software that runs Wikipedia. GitHub is a read-only mirror of Wikimedia's Gerrit repository. The example is a script that fills a new target-id column in the links tables. License: GPL-2.0-or-later.

**Limits of this example:** It stores no position. A restart begins at page 0 and passes quickly over finished rows, because the query selects only empty targets. It relies on operators to turn on writes to the new column first. It ignores whether the replica wait timed out. It marks itself complete when the loop ends, with no separate comparison. It also returns "complete" when the linktarget table does not exist yet, although no row was filled.

**Code and documents:**
- The table is walked in page-id ranges up to a maximum recorded at the start. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/maintenance/migrateLinksTable.php#L74-L95
- Both the select and the update touch only rows that are still empty, so repeats and live writes are safe. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/maintenance/migrateLinksTable.php#L111-L153
- The job waits for replicas after a set number of changed rows. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/maintenance/migrateLinksTable.php#L166-L179
- A completion record is written unless the job reports failure or a simulated run, and later runs are then skipped. The record is only as reliable as the job's own result. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/maintenance/includes/LoggedUpdateMaintenance.php#L22-L52

**What the authors wrote** (the part after the quote is our reading):
- 2022-07-13 (commit): "Fortunately, this was the case as opposed to failing to update those rows." Batch edges overlapped because BETWEEN includes both ends. Repeatable updates made the mistake harmless; a gap would have lost rows. https://github.com/wikimedia/mediawiki/commit/e8a6dc435297
- 2022-07-13 (commit): "On a live site configured for WRITE_NEW, no new templatelinks rows in which tl_target_id IS NULL should be added." The authors rely on live writers filling the column before the job runs. That ordering is what lets the job finish. https://github.com/wikimedia/mediawiki/commit/a74834e2b2f5
- 2023-09-07 (commit): "Currently, it only updates if the _target_id column is NULL which is not the case for pagelinks" On another table "not filled yet" was stored as zero, so the job found nothing to do. The test for unfinished rows must match each table's default. https://github.com/wikimedia/mediawiki/commit/d08010d6da55
- 2024-11-13 (commit): "doing a replication wait and optional sleep after writing a variable number of rows, usually 1 in my case" The author complains of noisy output and of waiting after almost every row. The message gives no timing. Waits are now tied to the number of rows changed. https://github.com/wikimedia/mediawiki/commit/6b24f52a10ad

## Lessons
- Save the position in the same transaction as the rows when you can. Vitess does this; gh-ost saves it separately, and three ways to lose changes on resume were reported in 2026.
- On resume, start listening for changes before the log reader starts, and compare the tables before you trust the result (gh-ost issues 1793 and 1781).
- A repeatable write can still destroy data. REPLACE removed unrelated rows in gh-ost when a new unique index was added.
- Start covering live writes before copying old rows. MediaWiki's script can finish only because new rows arrive already filled.
- A condition such as "only where empty" may be enough without a stored position, but it must match how the table really marks empty values.
- Overlapping ranges are safe when writes are repeatable. Gaps are never safe, so choose overlap if unsure.
- The position record itself can become a bottleneck, as Vitess found when one row was updated in every batch.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/backfill-a-large-table/
