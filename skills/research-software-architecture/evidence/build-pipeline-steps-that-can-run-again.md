# Build pipeline steps that can run again and fill in past days

Build the steps of a data pipeline so that each one can be repeated after a failure, or run for a day in the past, and the result is the same as if it had run once at the right time. Late rows arrive, two runs may overlap, and later steps wait for correct data.

## In short

**Usual way:** The usual start, which the guides of two widely used tools recommend, is a step that runs on a schedule and builds the whole table again with SQL. When that becomes slow or expensive, they change the large tables to daily partitions or an upsert, and read a few past days again. We found no survey that counts how many teams do this. Signs that you need more are long builds, a cost that grows every month, and late rows that nobody finds.

**Simpler option:** Build the complete table again on each run. Write it to a new table, test it, then swap the names in one step. There is no window, no late data problem and no separate backfill, because every run is a backfill. This stops being enough when a build takes too long or costs too much, or when the source no longer keeps old data. Then process one day at a time, and keep the full build as the repair tool.

**Too much when:** The whole table can be built again from the source in acceptable time. Do that each run and replace the old table in one step. The data is a one-time load that you check by hand and then throw the script away.

**Traps:**
- **Running a window again gives the same rows as running it once.** Without idempotent-operations, a retry after a timeout adds the day a second time, and revenue for that day doubles.
- **The window is an input of the run and does not depend on the clock.** Without a window from scheduled-jobs, a repeat of Monday on Wednesday reads Wednesday's data and stores it as Monday.
- **Every expected day is present, or is known to be missing.** Without checkpointing for each window, one failed day falls out of the look-back period and stays empty while later runs are green.
- **A late row is still counted.** Without selection by loading time, or a look-back window that is long enough, a row that arrives after its day was processed is skipped for good. Without reconciliation nobody notices.

**Try first:** Run the same day two times and compare all rows, not only the count. Expect: Both results are the same, except columns that record the run itself.

**Sources:**
- Best practices for materializations, dbt documentation: "when they take too long to query, make them tables, when the tables take too long to build, make them incremental" https://docs.getdbt.com/best-practices/materializations/5-best-practices
- Pradeep Kalluri, a data engineer at a bank. He does not say at which company it happened., 2026: When a day failed, the code quietly processed the last good day instead. Each run was reported as a success, and Saturday's data was stored 47 times. The team removed this fallback, wrote by key, and now checks in each step that the data has the expected date. The clean-up script ran for six hours. https://thenewstack.io/the-weekend-our-pipeline-processed-the-same-data-47-times/
- cal-itp/data-infra: The usual form. The table is divided by service date, and a run replaces whole days inside a window. https://github.com/cal-itp/data-infra/blob/9e2b0236afe2/warehouse/models/mart/gtfs/fct_vehicle_positions_trip_summaries.sql#L1-L24
- mitodl/ol-data-platform: New input is selected by loading order, not by event time. The last three hours are read again, and the key makes repeated rows replace themselves. https://github.com/mitodl/ol-data-platform/blob/356125f58029/src/ol_dbt/macros/tracking_log_load_watermark.sql#L5-L30
- mozilla/bigquery-etl: Written rules for each step. The date is an input, a whole partition is replaced, and a repeat gives the same or a similar result. https://github.com/mozilla/bigquery-etl/blob/8104ed710536/docs/reference/incremental.md#L12-L30

## Fits when
- A scheduled step reads data, changes it and writes a table or files that people or other steps use.
- Runs sometimes fail halfway, or a bug means that old days must be calculated again.
- Data for a day can still arrive or change after that day was processed.

## Too much when
- The whole table can be built again from the source in acceptable time. Do that each run and replace the old table in one step.
- The data is a one-time load that you check by hand and then throw the script away.
- The rows must be processed one by one within seconds. That is a stream. See ingest-events-without-double-counting.

## Simpler option
Build the complete table again on each run. Write it to a new table, test it, then swap the names in one step. There is no window, no late data problem and no separate backfill, because every run is a backfill. This stops being enough when a build takes too long or costs too much, or when the source no longer keeps old data. Then process one day at a time, and keep the full build as the repair tool.

## What most teams do
The usual start, which the guides of two widely used tools recommend, is a step that runs on a schedule and builds the whole table again with SQL. When that becomes slow or expensive, they change the large tables to daily partitions or an upsert, and read a few past days again. We found no survey that counts how many teams do this. Signs that you need more are long builds, a cost that grows every month, and late rows that nobody finds.

**The examples below:** Cal-ITP and MIT Open Learning use common tools in the usual way, although MIT runs more database engines than most teams. PUDL uses the simplest way and builds everything again. Mozilla is special because its large tables made a separate backfill tool worthwhile.
- Best practices for materializations, dbt documentation (official docs): "when they take too long to query, make them tables, when the tables take too long to build, make them incremental" The tool's own rule is to begin with the simple form and to process only new data when full builds are too slow. https://docs.getdbt.com/best-practices/materializations/5-best-practices
- Best practices, Apache Airflow documentation (official docs): "the tasks should produce the same outcome on every re-run" Airflow can repeat a failed task, so its guide asks for upserts and fixed partitions, and warns against reading the latest data. https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Pradeep Kalluri, a data engineer at a bank. He does not say at which company it happened., 2026:** When a day failed, the code quietly processed the last good day instead. Each run was reported as a success, and Saturday's data was stored 47 times. The team removed this fallback, wrote by key, and now checks in each step that the data has the expected date. The clean-up script ran for six hours. "The execution date and the data date must always match." **For you:** Let a step fail when its day is missing. Alarms for failed runs are not enough, so also check that a successful run contains the right day. https://thenewstack.io/the-weekend-our-pipeline-processed-the-same-data-47-times/
- **Tristan Handy, founder of the company behind dbt, about client projects with more than 1 TB of data, 2019:** He describes the ways he used to process only new rows. Reading the last three days again was almost as fast as reading only new rows, but it loses later rows until a full build. Finding every affected session was always correct and saved only about half of the time of a full build. "late-arriving facts have three days to arrive, after which point they are no longer eligible to be incorporated into our metrics" **For you:** Choose openly between fast with small gaps and correct but slow. If you choose the window, plan a regular full build for the rest. The author sells something here: His company sells a hosted version of dbt, the tool used in the examples. https://discourse.getdbt.com/t/on-the-limits-of-incrementality/303

## Patterns in it
- [ETL (Extract-Transform-Load)](patterns/etl.md): Splits the work into steps that read stored input and write stored output, so one step can be repeated without the others.
- [ELT (Extract, Load, Transform)](patterns/elt.md) (optional): The usual form with a warehouse. Loads the raw data first and changes it there with SQL, so a step can be built again without asking the source.
- [Upsert](patterns/upsert.md) (optional): Replaces rows by key when a whole day cannot be calculated again. It does not remove rows that disappeared.
- [Idempotent Operations](patterns/idempotent-operations.md): Makes a repeated run replace its own earlier output, by partition or by key. It never adds the same rows a second time.
- [Checkpointing](patterns/checkpointing.md): Records which windows are finished, only after the output is stored and tested. A scheduler such as Airflow keeps this list for you. A failed or skipped day stays visible as missing.
- [Scheduled Jobs](patterns/scheduled-jobs.md): Gives each run its window as an input, and has a rule for missed and overlapping runs. See scheduled-jobs-across-servers.
- [Reconciliation](patterns/reconciliation.md) (optional): Needed when a wrong number is costly. Tests for missing days and duplicate keys come first. Compares row counts, keys and totals with the source, for each day, so that a gap is found by a test and not by a reader.
- [Distributed Lock](patterns/distributed-lock.md) (optional): Allows one writer at a time for a table or partition, also when a person starts a backfill during the nightly run.

## Related pages
- [Choose how application data reaches a warehouse for reports](move-app-data-to-a-warehouse.md)
- [Fill or copy a large live table safely](backfill-a-large-table.md)
- [Generate and deliver scheduled reports written by an LLM](write-scheduled-reports-with-an-llm.md)
- [Handle bad records and source data that changes](handle-bad-records-and-changed-source-data.md)

## How it fits together
Our summary, not evidence.
1. Give every run its window as a parameter, for example start and end of one day in UTC. The code must not ask for "today" or "the newest data". A repeat two weeks later then reads the same period.
2. Keep the raw input unchanged. If the source changes or deletes old data, a repeat can only be correct when you kept a copy.
3. Decide which time selects the rows. The time of the event says which day a row belongs to. The time of loading says whether you have already seen it. Use the loading time to find new input, and write it to the day of the event. If you replace whole days, use it only to find which days changed, and then read those days completely. Otherwise three late rows replace a full day.
4. Write so that a repeat replaces. Choose between replacing the whole partition (all rows of one day), and an upsert, which updates a row with the same key or inserts it. Prefer the partition when a day can be calculated completely.
5. Know what each method leaves behind. An upsert does not remove a row that disappeared from the source. It also needs a key that the database enforces, and some data warehouses accept a unique key without checking it, so test for doubles after the load. Decide what counts as newer, such as the version or time that the source gives, because an old file that is loaded again must not replace later data. Some tools replace only the partitions that have new rows, so a day that is now empty keeps its old rows.
6. Check that the window and the partition use the same time zone and the same column. A window that cuts a day in the middle also replaces the full day with a part of it.
7. Read some days again on each run to catch late rows. Measure how late rows really arrive before you choose the number. Rows that are later still need a planned repair run.
8. Write to a temporary place, test there, then publish in one atomic step, which means readers see either the old or the new result. Test for missing days, duplicate keys, empty columns and a row count far from normal.
9. Start a step when its input for the same window is finished, not at a fixed clock time. After a repair, run the later steps for the same days too.
10. Allow one run at a time for the same output. Runs for different days may go in parallel only if no day needs the result of the day before.
11. Use the same code for normal runs and backfills. Send a large backfill to a separate table first, limit how much runs at once, and check the expected cost.

## What must stay true
- **Running a window again gives the same rows as running it once.** Without idempotent-operations, a retry after a timeout adds the day a second time, and revenue for that day doubles.
- **The window is an input of the run and does not depend on the clock.** Without a window from scheduled-jobs, a repeat of Monday on Wednesday reads Wednesday's data and stores it as Monday.
- **Every expected day is present, or is known to be missing.** Without checkpointing for each window, one failed day falls out of the look-back period and stays empty while later runs are green.
- **A late row is still counted.** Without selection by loading time, or a look-back window that is long enough, a row that arrives after its day was processed is skipped for good. Without reconciliation nobody notices.
- **Readers never see a half-written or untested day.** Without an atomic publish step after the tests, a crash halfway shows a day with half of its orders.
- **Two runs cannot mix their results in one partition.** Without distributed-lock or the limit of your scheduler, a manual backfill and the nightly run both delete and insert the same day, and the day holds rows twice.

## Tests worth having
- **Run twice:** Run the same day two times and compare all rows, not only the count. Expect: Both results are the same, except columns that record the run itself.
- **Crash in the middle:** Stop the step after it has written half of its output, then start it again. Expect: Readers saw the old result until the second run finished. No row is missing or repeated.
- **Late row:** Load a row for a day that was processed yesterday, and another for a day before the look-back window. Expect: The first is included in the next run. The second is reported, and the repair run includes it.
- **Row removed at the source:** Delete one input row and process its day again. Repeat with a day that has no rows left. Expect: The row is gone from the output, and the empty day is really empty.
- **Skipped days:** Stop the scheduler for longer than the look-back window, then start it. Expect: The missing days are listed or filled. The pipeline does not report complete success.
- **Two runs at once:** Start a manual backfill for yesterday while the scheduled run writes yesterday. Expect: One waits or is refused, and the final rows equal a single run.
- **Old day with new code:** Run a day from last year with the current code in a test table. Expect: It works, or it stops with a clear message. It does not use today's prices or settings for old rows without a decision.

## cal-itp/data-infra
The data pipeline of Cal-ITP, a public transport program in California. It uses Airflow to start work, and dbt to build tables with SQL in BigQuery. License: AGPL-3.0.

**Limits of this example:** The normal window is counted back from the current date, so a repeat on another day covers other days unless somebody sets the dates. A row that arrives after the five days needs a manual run. The schedule runs on five days a week and does not start missed runs again. In the model shown we saw no lock against a second run. We read the code and did not run it.

**Code and documents:**
- The usual form. The table is divided by service date, and a run replaces whole days inside a window. https://github.com/cal-itp/data-infra/blob/9e2b0236afe2/warehouse/models/mart/gtfs/fct_vehicle_positions_trip_summaries.sql#L1-L24
- One shared piece of code gives the window. An operator can set the start date for a backfill, and the normal run uses the look-back. https://github.com/cal-itp/data-infra/blob/9e2b0236afe2/warehouse/macros/incremental_filter_ranged.sql#L1-L20
- The normal look-back of the project is five days. Some tables use other values. https://github.com/cal-itp/data-infra/blob/9e2b0236afe2/warehouse/dbt_project.yml#L30-L35
- Missed schedule times are not started later. Here the look-back window covers short gaps. https://github.com/cal-itp/data-infra/blob/9e2b0236afe2/airflow/dags/dbt_daily_dag.py#L26-L40

**What the authors wrote** (the part after the quote is our reading):
- 2026-07-21 (issue): "so every warehouse build re-derives" This table was built completely on each run. The issue says that past days never change, and names a cost of about 129 dollars a month. Cost was the reason to change, and not wrong results. It was closed as a duplicate of issue 4602. https://github.com/cal-itp/data-infra/issues/5549
- 2026-08-11 (pull request, merged): "Routine builds will therefore be limited to the configured lookback window rather than repeatedly scanning the model's full history." The author measured about 1.46 TiB for a full build and 152.6 MiB for one day. Row and key counts matched the old table, but a full comparison still found 44 different rows out of 120,871. The author traced them to trips that cross midnight in UTC and to rows with equal times, and accepted them. Our conclusion is that equal counts alone do not prove equal data. https://github.com/cal-itp/data-infra/pull/5642

## mitodl/ol-data-platform
The data platform of MIT Open Learning. It uses Dagster to start work and dbt to build tables about online courses. License: BSD-3-Clause.

**Limits of this example:** The data goes through more than one database engine, which most teams do not have. The three-hour overlap is a fixed number. A load that takes longer to become visible could still be missed. Repair of older rows is a manual run with dates.

**Code and documents:**
- New input is selected by loading order, not by event time. The last three hours are read again, and the key makes repeated rows replace themselves. https://github.com/mitodl/ol-data-platform/blob/356125f58029/src/ol_dbt/macros/tracking_log_load_watermark.sql#L5-L30
- A large rebuild is cut into date ranges that do not touch each other. https://github.com/mitodl/ol-data-platform/blob/356125f58029/src/ol_dbt/macros/tracking_log_load_watermark.sql#L51-L55
- The key has six columns. A run deletes the rows with the same key and inserts them again. https://github.com/mitodl/ol-data-platform/blob/356125f58029/src/ol_dbt/models/staging/mitxpro/stg__mitxpro__openedx__tracking_logs__user_activity.sql#L10-L18

**What the authors wrote** (the part after the quote is our reading):
- 2026-11-13 (pull request, merged): "A row whose file lands after a build has already passed its event time was therefore skipped permanently." The common rule "take rows newer than the newest one I have" lost 551,707 rows of one source in 60 days, by the author's count. That was under half a percent, so it was easy to miss. https://github.com/mitodl/ol-data-platform/pull/3380
- 2026-11-13 (pull request, merged): "so the same event gets a different unique-key value on each engine" The key contained a time as text, and two engines wrote it differently. A repeated run in a test then stored 31,092 rows twice. A key is only useful if it is exactly equal each time. https://github.com/mitodl/ol-data-platform/pull/3380
- 2026-11-25 (pull request, merged): "so each nightly run skips the tracking-log rows that land after it" The first fix did not reach a later step that had its own event-time rule. Every step that selects "new" rows needs the same check. https://github.com/mitodl/ol-data-platform/pull/3510
- 2026-10-09 (pull request, merged): "to delete turns that no longer exist upstream" Replacing by key left rows behind that the source no longer had. The step now removes them itself. https://github.com/mitodl/ol-data-platform/pull/2922

## mozilla/bigquery-etl
The queries and tools that build Mozilla's usage tables in BigQuery. License: MPL-2.0.

**Limits of this example:** This is a large company with its own backfill tool and two pull requests for each backfill. A small team can do the same steps by hand. The rule against two backfills looks only at the entries for one table. It does not stop a normal run that writes at the same time. The code and pages we read do not show measured results.

**Code and documents:**
- Written rules for each step. The date is an input, a whole partition is replaced, and a repeat gives the same or a similar result. https://github.com/mozilla/bigquery-etl/blob/8104ed710536/docs/reference/incremental.md#L12-L30
- A backfill is written to a separate table, checked by a person, and only then published. https://github.com/mozilla/bigquery-etl/blob/8104ed710536/docs/cookbooks/backfilling_a_table.md#L16-L21
- Only one backfill for a table can be open at a time. https://github.com/mozilla/bigquery-etl/blob/8104ed710536/bigquery_etl/backfill/validate.py#L152-L161

**What the authors wrote** (the part after the quote is our reading):
- 2025-02-21 (pull request, merged): "to attempt to make users think about data continuity issues but it doesn't cover everything" Some tables use the previous day's result. Repairing one old day is then not enough, because every later day depends on it. The tool copies the day before into the test table and refuses a backfill that ends in the past, unless a person overrides this. https://github.com/mozilla/bigquery-etl/pull/7074
- 2025-03-12 (pull request, merged): "A check for old backfills still in initiate state and an option to skip old backfills in the schedule command were added." Temporary backfill tables now expire after 30 days, and an entry that waited too long does not run. Unfinished backfills need an end too. https://github.com/mozilla/bigquery-etl/pull/7044

## catalyst-cooperative/pudl
PUDL, an open collection of cleaned data about the energy system of the United States. It chose the simple option and builds everything again. License: MIT.

**Limits of this example:** The sources are files that agencies publish from time to time, so new events do not arrive every minute. The build runs on a rented cloud machine, and one failed test stops the publication of every table.

**Code and documents:**
- The complete pipeline is the normal run. It is skipped when nothing was merged. https://github.com/catalyst-cooperative/pudl/blob/1d230592c5cc/docs/dev/nightly_data_builds.rst#L7-L10
- The new data is published only if the build, the data tests and the row count check have all succeeded. https://github.com/catalyst-cooperative/pudl/blob/1d230592c5cc/builds/pudl_batch.sh#L355-L364
- The number of rows for each year is compared in both directions, so a year that is completely missing also fails. https://github.com/catalyst-cooperative/pudl/blob/1d230592c5cc/dbt/macros/row_counts_per_partition.sql#L28-L39

**What the authors wrote** (the part after the quote is our reading):
- 2025-05-14 (pull request, merged): "found that the row-counts checks don't fail if you're completely missing a year" The first test compared only years that existed on both sides. A test for missing data must start from the list of expected periods. https://github.com/catalyst-cooperative/pudl/pull/4153
- 2025-07-31 (pull request, merged): "We want to not run row count tests when they are likely to fail spuriously" The check was turned off for the small test build, where the counts are different on purpose. Our conclusion is that a test that often fails for no reason is soon ignored. https://github.com/catalyst-cooperative/pudl/pull/4491

## Lessons
- Start with a full build. Cal-ITP changed single tables to daily windows when their cost was measured, and PUDL still builds everything.
- Do not use the newest event time as the marker for "already read". MIT lost late rows this way, in two steps one after the other.
- Replacing by key and replacing by day have different faults. A key can leave deleted rows behind. A day can be replaced by an incomplete one.
- A look-back window hides short gaps only. Keep a list of finished days, because a day that failed before the window is not repaired by later runs.
- Test for what should be there. Counting the rows that exist does not find a missing year.
- When a step reads its own earlier result, a repair must run from the repaired day until today. Avoid such steps, or limit how far back they read.
- Compare whole rows when you change how a table is built. Equal counts hid 44 different rows at Cal-ITP.

## What this does not show
None of the four projects shows two runs that write one partition at the same moment, so the lock advice is ours. The warnings about empty days and about incomplete input come from how the write methods work, and not from a reported fault here. Tools differ, so test your own. We found no measurement of how often teams must run a day again.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/build-pipeline-steps-that-can-run-again/
