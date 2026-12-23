# Change a live database schema without stopping the application

Move data from an old column or table shape to a new one while old and new versions of the application are both running, and keep a way back until the old shape is dropped.

## In short

**Usual way:** Most teams run the migration tool of their framework once during each deploy, and most changes only add a table or a column. To rename or remove something, the well-known method is expand and contract, also called parallel change. We are fairly sure of the first part; how many teams use the full method with writes to both shapes is not known. You need it when old and new code run at the same time and the old shape is still in use.

**Simpler option:** For a purely additive change, add the nullable column or table with a short lock timeout, then deploy the code that uses it. If a short outage is acceptable, stop writers, migrate in one step, and restart.

**Too much when:** The change only adds a nullable column or a new table that no running code uses yet. A short maintenance window is acceptable, or one process owns the database.

**Traps:**
- **Every application version that can still be running works with the current schema.** Without expand-contract-migration, a rename or drop lands while old processes still use the column. Users see errors on every request those processes serve until the rollout ends.
- **Until old writes are deliberately stopped, both shapes contain every committed write.** Without dual-write, rows changed after the backfill passes them exist in one shape only. Users see recent edits disappear when reads switch, or when you roll back.
- **Running the backfill twice gives the same result as running it once.** Without idempotent-operations, a restart after a crash inserts duplicates or puts an old value over a newer one. Users see repeated entries or reverted edits.
- **Reads switch, and old data is dropped, only after the new data has been shown to match.** Without reconciliation, a dual-write bug stays hidden until the switch. Users see missing or phantom records, and after the drop there is no source left to repair from.

**Try first:** At every stage, run the previous and next application versions together against one database and create, edit, read and delete the same records from both. Expect: No errors, and each version sees the other's changes.

**Sources:**
- Heroku documentation, release phase: "The release phase enables certain tasks to be run before a new release of an app is deployed." https://devcenter.heroku.com/articles/release-phase
- Autumn, a young company with a billing product, 2026: They changed the sorting rule of text columns directly on live tables. After two of four tables, the main query could no longer use its indexes and the database was overloaded. The way back needed the same lock and failed. They had to disconnect the application. About 10% of API requests failed for over an hour. https://useautumn.com/blog/post-mortem-database-outage-caused-by-collation-migration-locking-conflict
- wikimedia/mediawiki: MediaWiki's general stages, built from separate bits for reading and writing each schema. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/Defines.php#L323-L339
- mastodon/mastodon: Post-deployment migrations are left out when an environment variable is set. Without it, they run together with the others. https://github.com/mastodon/mastodon/blob/6e98c3131289/lib/mastodon/database.rb#L30-L44
- getsentry/sentry: A field can leave the application only if inserts that omit it still succeed. The first step changes no database column. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/new_migrations/monkey/fields.py#L38-L74

## Fits when
- You rename, split, retype or move a column or table that running code reads or writes.
- Deploys are rolling, so two application versions share one database for minutes or longer.
- You must be able to roll the application back after the new schema is in use.

## Too much when
- The change only adds a nullable column or a new table that no running code uses yet.
- A short maintenance window is acceptable, or one process owns the database.
- The data can be rebuilt cheaply, for example a cache table.

## Simpler option
For a purely additive change, add the nullable column or table with a short lock timeout, then deploy the code that uses it. If a short outage is acceptable, stop writers, migrate in one step, and restart.

## What most teams do
Most teams run the migration tool of their framework once during each deploy, and most changes only add a table or a column. To rename or remove something, the well-known method is expand and contract, also called parallel change. We are fairly sure of the first part; how many teams use the full method with writes to both shapes is not known. You need it when old and new code run at the same time and the old shape is still in use.

**The examples below:** Mastodon is closest to an ordinary team, because it uses normal framework migrations and a second step after the deploy. MediaWiki and Sentry are special because their tables are very large and they cannot stop.
- Heroku documentation, release phase (official docs): "The release phase enables certain tasks to be run before a new release of an app is deployed." The page lists schema migrations as one of these tasks, so a migration step before the new code starts is a normal part of a deploy. https://devcenter.heroku.com/articles/release-phase
- Martin Fowler, Parallel Change (guide): "Most database refactorings follow the parallel change pattern, where the migrate phase is the transition period between the original and the new schema" Expand, migrate and contract is the known name and method for a change that is not only an addition. https://martinfowler.com/bliki/ParallelChange.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Autumn, a young company with a billing product, 2026:** They changed the sorting rule of text columns directly on live tables. After two of four tables, the main query could no longer use its indexes and the database was overloaded. The way back needed the same lock and failed. They had to disconnect the application. About 10% of API requests failed for over an hour. "the ALTER TABLE needs an exclusive lock on the table, and there were always active queries holding locks" **For you:** A small change of a column type can break queries that join to other tables. Add a new column, write both, copy, then switch, as they do now. Then the way back does not need a lock during an outage. https://useautumn.com/blog/post-mortem-database-outage-caused-by-collation-migration-locking-conflict
- **Stripe, a payment company, 2017:** They moved hundreds of millions of subscriptions to a new table without a stop. They wrote to both tables, copied old rows, switched reads, then writes, and removed the old data last. In production they compared old and new results and got an alert at the first difference. "We never attempted to change more than a few hundred lines of code at one time." **For you:** The order of steps fits a small team too. The large tools do not. A script that copies in small batches and a check that compares both tables are enough for most databases. https://stripe.com/blog/online-migrations

## Patterns in it
- [Expand-Contract Migration](patterns/expand-contract-migration.md): Split the change into add, migrate and remove steps, each compatible with every application version that may still be running.
- [Dual Write](patterns/dual-write.md): Write the old and new shapes in one database transaction from before the backfill until rollback to old readers is no longer needed.
- [Idempotent Operations](patterns/idempotent-operations.md): Let the backfill of existing rows run again after a crash without duplicating rows or overwriting newer values.
- [Reconciliation](patterns/reconciliation.md): Compare old and new data, and repair differences, before reads switch and again before the old shape is dropped.
- [Timeout](patterns/timeout.md): Limit how long a schema statement waits for its table lock and how long it may then run, so it fails instead of queueing all traffic behind it.
- [Feature Toggle](patterns/feature-toggle.md) (optional): Change read and write stages by configuration instead of by deploy, with separate settings for each.
- [Backpressure](patterns/backpressure.md) (optional): Pause the backfill when replicas lag or the database is overloaded. Needed for large tables.
- [Pessimistic Locking](patterns/pessimistic-locking.md) (optional): Lock a source row and read it again while the backfill copies it, so a live edit cannot slip in between. A conditional update that checks the old value also works.
- [Upsert](patterns/upsert.md): In the Mastodon example, the backfill writes batches with an upsert on a unique key, so it can run again after a crash.
- [Automated Rollback](patterns/automated-rollback.md): Is safe only if the old code can still work with the changed database.

## Related pages
- [Fill or copy a large live table safely](backfill-a-large-table.md)
- [Take a payment or order and reliably tell other services](pay-and-notify.md)
- [Generate and deliver scheduled reports written by an LLM](write-scheduled-reports-with-an-llm.md)
- [Build and release software through a fast and safe pipeline](build-a-deploy-pipeline.md)

## How it fits together
Our summary, not evidence.
1. Add the new column or table. Make it nullable or give it a database default. Set a short lock timeout and retry if it fails.
2. Deploy code that writes both shapes in one transaction and still reads the old one. Apply the same validation and early exits to both writes.
3. Wait until no process that writes only the old shape is running. Include job workers, scheduled jobs and consoles.
4. Backfill existing rows in small, repeatable batches. Lock each source row and read it again in the transaction that writes the copy, so a value read earlier never overwrites or duplicates a live write.
5. Compare the two shapes, repair differences, and find the cause of each difference before continuing.
6. Switch reads to the new shape. Keep writing both, so switching back loses nothing.
7. After a safe period, make the old columns nullable or give them a default, then stop writing the old shape. From here, going back needs a reverse backfill.
8. Deploy code that does not mention the old shape at all, including ORM column lists. Drop it only after that deploy is complete.

## What must stay true
- **Every application version that can still be running works with the current schema.** Without expand-contract-migration, a rename or drop lands while old processes still use the column. Users see errors on every request those processes serve until the rollout ends.
- **Until old writes are deliberately stopped, both shapes contain every committed write.** Without dual-write, rows changed after the backfill passes them exist in one shape only. Users see recent edits disappear when reads switch, or when you roll back.
- **Running the backfill twice gives the same result as running it once.** Without idempotent-operations, a restart after a crash inserts duplicates or puts an old value over a newer one. Users see repeated entries or reverted edits.
- **Reads switch, and old data is dropped, only after the new data has been shown to match.** Without reconciliation, a dual-write bug stays hidden until the switch. Users see missing or phantom records, and after the drop there is no source left to repair from.
- **A schema statement never holds up normal traffic for longer than a small, fixed time.** Without timeout, the statement waits behind one long query while later queries queue behind the statement. Users see the whole application hang. A lock timeout limits only the wait; a statement that rewrites the table while holding the lock also needs a statement timeout or a safer form.

## Tests worth having
- **Mixed versions:** At every stage, run the previous and next application versions together against one database and create, edit, read and delete the same records from both. Expect: No errors, and each version sees the other's changes.
- **Second write fails:** Force the write to the new shape to fail after the write to the old shape has succeeded. Expect: The transaction rolls back both. Neither shape has the change.
- **Rejected request:** Send a request that validation rejects or that changes nothing while both shapes are being written. Expect: Neither shape gains a row.
- **Backfill killed midway:** Kill the backfill between two statements of one batch, edit a row in that batch through the application, then run the backfill again. Expect: No duplicates, and the application's edit survives.
- **Blocked schema statement:** Hold an open transaction on the table, run the schema change, and send normal queries. Expect: The schema change fails after its lock timeout, and normal queries continue.
- **Roll reads back:** Switch reads to the new shape, write for a while, then switch reads back. Expect: Every write made in between is visible in the old shape.

## wikimedia/mediawiki
The software that runs Wikipedia. GitHub is a read-only mirror of Wikimedia's Gerrit repository. The example moves file records from the image and oldimage tables to file and filerevision. License: GPL-2.0-or-later.

**Limits of this example:** The migration is still in progress, and the core default is the old schema only. The check that repairs differences was written after bad rows were found, not before. There is no automatic gate that stops an operator from switching reads too early. The migration script keeps no stored position; an operator restarts it with --start, or from the beginning. It reads each current image row before taking the locks and does not use the locked copy. By our reading, an upload in that gap can leave a duplicate revision row; we did not run this. The general stage list in Defines.php places the backfill after old writes stop, but this migration keeps writing both.

**Code and documents:**
- MediaWiki's general stages, built from separate bits for reading and writing each schema. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/Defines.php#L323-L339
- The write to the new tables. It runs in the same atomic section as the old-table write, after the no-change check has had a chance to return. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/FileRepo/File/LocalFile.php#L2020-L2052
- The shared query builder for file rows chooses the schema to read from the read bits, not the write bits. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/includes/FileRepo/File/FileSelectQueryBuilder.php#L27-L49
- The backfill locks one file's old and new rows, then skips revisions that already exist, so it can run again. The current image row itself comes from a read before the lock (see differs_from_ideal). https://github.com/wikimedia/mediawiki/blob/516bddd2fded/maintenance/migrateFileTables.php#L142-L196
- The later repair script, with the cause of the difference written down. https://github.com/wikimedia/mediawiki/blob/516bddd2fded/maintenance/cleanupPhantomFileRevisions.php#L19-L32

**What the authors wrote** (the part after the quote is our reading):
- 2025-01-06 (commit): "file: Basic support for writing to the new file tables" The first behaviour change was writing to the new tables. Reading from them came much later, which suggests the authors wanted the new data complete first. https://github.com/wikimedia/mediawiki/commit/dea746d28b0a
- 2026-04-24 (commit): "it should be noop write now and will prevent any writes on the old tables when we finally switch off writes" The code for stopping old writes was shipped before it was used. The rewrite also moved the rejection check ahead of the new-table write. The later cleanup script names this commit as the end of the phantom rows, though the message does not mention that effect. https://github.com/wikimedia/mediawiki/commit/b992592266f4
- 2026-06-25 (commit): "Change logical AND && to bitwise AND & when evaluating FileSchemaMigrationStage flags" Stage checks were spread over several classes and some were wrong. Our interpretation is that each stage needs its own tests, because the mistake only appears when the old tables are switched off. https://github.com/wikimedia/mediawiki/commit/a480bffe4361
- 2026-12-03 (commit): "To clean up rows created by mistake in T439616, it's 0.3% of rows" For a time the new-table write ran before a check that could reject the upload, so the new tables gained rows the old ones never had. Comparing the schemas is what makes such a small error visible. https://github.com/wikimedia/mediawiki/commit/77a4aec84bab

## mastodon/mastodon
The social network server behind mastodon.social and thousands of other servers. The example moves local accounts' signing keys from columns on accounts to a keypairs table. License: AGPL-3.0-or-later.

**Limits of this example:** It does not write both shapes. New accounts get keys only in the new table, reads fall back to the old columns, and the backfill clears the old columns as it goes. That is simpler, but once it starts an older application version cannot read the moved keys without running the down migration. The upsert and the clearing of a batch are separate statements with no surrounding transaction or row lock. We found no lock timeout in the migration code we read.

**Code and documents:**
- Post-deployment migrations are left out when an environment variable is set. Without it, they run together with the others. https://github.com/mastodon/mastodon/blob/6e98c3131289/lib/mastodon/database.rb#L30-L44
- During the transition, reads prefer the new table and fall back to the old columns. https://github.com/mastodon/mastodon/blob/fbc8f5e20023/app/models/account.rb#L304-L320
- The backfill copies in batches with an upsert on a unique key, then clears the old values. A crash between the two is repaired by running it again. https://github.com/mastodon/mastodon/blob/6e98c3131289/db/post_migrate/20260702144128_migrate_local_account_keypairs.rb#L22-L46
- The new code hides the old column from the ORM, so it can be dropped once this code is running. https://github.com/mastodon/mastodon/blob/6e98c3131289/app/models/account.rb#L65-L66
- The drop is a post-deployment migration. https://github.com/mastodon/mastodon/blob/6e98c3131289/db/post_migrate/20261016161747_remove_private_key_from_accounts.rb#L3-L7

**What the authors wrote** (the part after the quote is our reading):
- 2018-07-31 (pull request, merged): "Run `SKIP_POST_DEPLOYMENT_MIGRATIONS=true rails db:migrate` first" This change moved status counters to their own table. Its instructions put the restart between the two migration runs, so the cleanup migration waits until old processes are gone. https://github.com/mastodon/mastodon/pull/8104
- 2018-08-12 (pull request, merged): "By default they are run together with db:migrate." This added the split itself, adopted from GitLab. The safe order is opt-in; an operator who does not set the variable runs both kinds of migration together. https://github.com/mastodon/mastodon/pull/8182
- 2026-06-29 (pull request, merged): "Falls back to `private_key` attribute otherwise. The fallback will be necessary to provide a clear migration path." Code that could read both places was merged before any data moved. https://github.com/mastodon/mastodon/pull/39662
- 2026-07-01 (pull request, merged): "new local accounts could be created between pre-deployment migrations and the time the server is restarted" The authors saw that a backfill run before the restart would miss rows still being written by old processes. This is the central ordering rule when there is no dual write. https://github.com/mastodon/mastodon/pull/39686
- 2026-07-02 (pull request, merged, comment): "Re-running it took less than 5 seconds, so skipping already-migrated accounts is effective." Asked whether the job could be interrupted, the author tried it on 6.2 million accounts. The first run took 15 minutes. A backfill that selects only unfinished rows needs no stored position. https://github.com/mastodon/mastodon/pull/39686#issuecomment-4867894844
- 2026-08-21 (pull request, merged): "Opened as a draft because we need to add a database migration" The removal was proposed separately and merged in October, after the release that moved the keys. We read the delay as deliberate; the authors also wrote that there was no urgency. https://github.com/mastodon/mastodon/pull/40236

## getsentry/sentry
Sentry's error tracking platform, which runs sentry.io on PostgreSQL. The example is the migration framework that every Sentry schema change goes through. License: FSL-1.1-ALv2.

**Limits of this example:** The framework covers locking and removal. It does not provide dual writes, backfills or data comparison. It checks that a removal has two steps, but it cannot check that the first step was fully deployed; the authors say people must ensure that. Lock and statement timeouts are unset in the public default settings, so a self-hosted installation gets no limit unless it sets one.

**Code and documents:**
- A field can leave the application only if inserts that omit it still succeed. The first step changes no database column. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/new_migrations/monkey/fields.py#L38-L74
- The real drop is refused if the field was not first moved to pending. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/new_migrations/monkey/state.py#L67-L94
- Hand-written SQL also gets the configured lock and statement timeouts. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/new_migrations/monkey/special.py#L27-L46
- When MIGRATION_SKIP_DANGEROUS is set, post-deployment migrations are skipped but recorded as applied, so someone must remember to run them. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/new_migrations/monkey/executor.py#L140-L149

**What the authors wrote** (the part after the quote is our reading):
- 2021-05-01 (pull request, merged): "if we do block on attempting to apply DDL to a table we won't take down Sentry" The first goal of the automated checks was to make a blocked migration fail by itself instead of blocking the product. https://github.com/getsentry/sentry/pull/25802
- 2024-10-11 (pull request, merged): "We had an incident where a migration couldn't acquire a lock to modify `sentry_groupedmessage` and took down production." The timeout already existed but did not cover hand-written SQL or Python steps. A safety rule with one exception failed at that exception. https://github.com/getsentry/sentry/pull/79052
- 2024-11-21 (pull request, merged): "we still need to be careful to make sure that the pending deletion merges and deploys first, and then the real deletion" The two-step removal became a tool instead of a manual procedure, but the authors state that the wait between the steps is still a human duty. https://github.com/getsentry/sentry/pull/81098
- 2026-04-17 (pull request, merged): "Altering the length of a varchar column should be safe, since postgres doesn't need to rewrite the table." The same text explains that the change discarded column statistics and caused an incident through bad query plans. A fast statement is not always a safe one. https://github.com/getsentry/sentry/pull/113370

## Lessons
- Order matters more than tooling. A backfill that runs while old writers are still alive misses rows (Mastodon PR 39686).
- Dual writes need the same validation order in both paths. MediaWiki wrote the new rows before a rejection check and later had to remove phantom rows.
- Keep read and write stages separate, and test each combination. MediaWiki's wrong flag checks only mattered once old tables were switched off.
- Apply lock timeouts to every statement, including hand-written SQL. Sentry's outage came through the uncovered case.
- Removing a column takes two ordered steps with a finished rollout between them. Sentry uses two deploys; Mastodon uses one release with a post-deployment migration. Tools can enforce the order but not the wait (Sentry PR 81098).

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/zero-downtime-schema-change/
