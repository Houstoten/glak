# Handle bad records and source data that changes

Load data that somebody else controls without letting wrong rows or changed columns damage your tables. Each fault either stops the load or is set aside with a reason, the right person hears about it, and the rows can be repaired and loaded again.

## In short

**Usual way:** The usual default is to stop the load at the first bad row, because common databases and test tools do that unless you change a setting. Many teams then allow some bad rows, or turn a check into a warning, when stopping costs too much. That second step, and how few teams have a written contract with the source, is our judgement. The sign that you need more is a person who removes bad rows by hand every week.

**Simpler option:** Stop at the first fault. Read the columns by name, or check that the header is the one you expect, because many load commands go by position. Give the target table types and not-null rules, load everything in one transaction, and send the error to a person. The last good data stays in place. This is the default of common database load commands. It stops being enough when one bad row a day blocks thousands of good ones, or when nobody can correct the source before the data is needed.

**Too much when:** Your own application writes the table and its database already has types and constraints. See validate-input-at-the-edges. A user uploads a file and waits for the answer. See import-a-large-file-from-a-user.

**Traps:**
- **No row disappears without a count and a reason.** Without reconciliation, a filter drops every order from a new country, and the report looks normal but is too low.
- **A changed meaning or type cannot enter the clean tables unnoticed.** Without anti-corruption-layer and a check of types, an amount that changes from euros to cents is loaded as a valid number, one hundred times too high.
- **The last good data stays available when a load is refused.** Without a refusal before the write, a partner's empty answer replaces the full table, and every page that uses it is empty.
- **The original input is kept until the repair is finished.** Without a raw copy in etl, a mistake in your own cleaning rule cannot be corrected, because the old values are gone.

**Try first:** Load 1,000 rows where one has text in a number field. Expect: Your written rule is followed. Either nothing is loaded, or 999 rows are loaded and one is set aside with its reason.

**Sources:**
- COPY, PostgreSQL documentation: "By default, COPY will fail if it encounters an error during processing." https://www.postgresql.org/docs/current/sql-copy.html
- Cloudflare, a large network company, about its public DNS service, 2023: A list that they load from outside got a new, announced type of record. Their parser refused the whole file, and the servers kept using the last good copy without telling anybody. After about two weeks the signatures in that copy ended, and lookups failed for four hours. https://blog.cloudflare.com/1-1-1-1-lookup-failures-on-october-4th-2023/
- mitodl/ol-data-platform: New columns are allowed, but a changed type stops the load. The comment gives the reason for each choice. https://github.com/mitodl/ol-data-platform/blob/356125f58029/src/ol_dlt/ol_dlt/config.py#L105-L115
- mozilla/gcp-ingestion: Each message is checked against a written schema at the entry. A failure is counted for each type of document, and then passed on as an error. https://github.com/mozilla/gcp-ingestion/blob/f6fb7bac6196/ingestion-beam/src/main/java/com/mozilla/telemetry/decoder/ParsePayload.java#L181-L187
- catalyst-cooperative/pudl: An unknown column and a missing column both stop the load, and the message lists the names. https://github.com/catalyst-cooperative/pudl/blob/1d230592c5cc/src/pudl/extract/extractor.py#L350-L369

## Fits when
- You load data from another team, a partner, an API or published files, on a schedule or all the time.
- Columns can be added, renamed or removed, or a type can change, without a warning to you.
- People make decisions from the result, so a wrong number is worse than a late one.

## Too much when
- Your own application writes the table and its database already has types and constraints. See validate-input-at-the-edges.
- A user uploads a file and waits for the answer. See import-a-large-file-from-a-user.
- The load happens once and a person looks at the result.

## Simpler option
Stop at the first fault. Read the columns by name, or check that the header is the one you expect, because many load commands go by position. Give the target table types and not-null rules, load everything in one transaction, and send the error to a person. The last good data stays in place. This is the default of common database load commands. It stops being enough when one bad row a day blocks thousands of good ones, or when nobody can correct the source before the data is needed.

## What most teams do
The usual default is to stop the load at the first bad row, because common databases and test tools do that unless you change a setting. Many teams then allow some bad rows, or turn a check into a warning, when stopping costs too much. That second step, and how few teams have a written contract with the source, is our judgement. The sign that you need more is a person who removes bad rows by hand every week.

**The examples below:** PUDL follows the default and stops. MIT Open Learning is an ordinary data team that stops for a changed type and accepts new columns. Mozilla is special, because its messages never stop arriving and it cannot wait for one bad message.
- COPY, PostgreSQL documentation (official docs): "By default, COPY will fail if it encounters an error during processing." The normal load command of PostgreSQL stops. Leaving out bad rows is an option that you must choose. https://www.postgresql.org/docs/current/sql-copy.html
- BigQuery API reference, load job settings (official docs): "The default value is 0, which requires that all records are valid." BigQuery also accepts no bad record unless you set a higher limit. https://cloud.google.com/bigquery/docs/reference/rest/v2/Job
- Test severity, dbt documentation (official docs): "Maybe 1 duplicate record can count as a warning, but 10 duplicate records should count as an error." A failed data test is an error by default, and a team can set a limit between a warning and an error. https://docs.getdbt.com/reference/resource-configs/severity

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Cloudflare, a large network company, about its public DNS service, 2023:** A list that they load from outside got a new, announced type of record. Their parser refused the whole file, and the servers kept using the last good copy without telling anybody. After about two weeks the signatures in that copy ended, and lookups failed for four hours. "It should not have been the case that serving a stale root zone file went unnoticed for as long as it did." **For you:** Keeping the last good data is right, but only with an alarm on its age. Decide how old the data may become before it is worse than no data. https://blog.cloudflare.com/1-1-1-1-lookup-failures-on-october-4th-2023/
- **Cloudflare, a large network company, 2025:** A change of database permissions made one query return many columns twice. The query built a file that every server loads. The file doubled in size and passed a limit of 200 entries, and the program stopped instead of refusing the file. Much of their traffic failed until they put back an older file. "Unfortunately, there were assumptions made in the past, that the list of columns returned by a query like this would only include the “default” database" **For you:** Treat a file from your own system like one from a stranger. Check the number of rows and repeats before it replaces the old one, and keep the old one when a check fails. https://blog.cloudflare.com/18-november-2025-outage/

Not found: No first-hand report was found from a small data team, for example about rows set aside and repaired later. The results were articles by sellers of data tools and pages that refuse scripts.

## Patterns in it
- [ETL (Extract-Transform-Load)](patterns/etl.md): Keeps the raw input as it arrived, apart from the cleaned tables, so every repair can start again from the original.
- [Input Validation](patterns/input-validation.md): Checks columns, types, required values and ranges before a row reaches the clean tables.
- [Anti-Corruption Layer](patterns/anti-corruption-layer.md): Usually the first cleaning step, often called staging. Translates source names, types and codes into yours in one place. A change at the source is then one change in your code.
- [Fail Open or Fail Closed](patterns/fail-open-or-closed.md): States for each fault whether the load stops or continues without the row.
- [Dead Letter Queue](patterns/dead-letter-queue.md) (optional): Holds the rows that were set aside, with the reason, the source and the time, until they are repaired or given up.
- [Idempotent Operations](patterns/idempotent-operations.md): Lets a repaired row or a whole period be loaded again without a second copy.
- [Reconciliation](patterns/reconciliation.md): Checks that rows read equal rows loaded plus rows set aside, and compares totals with the source.
- [Data Contract](patterns/data-contract.md) (optional): Writes down fields, types, meaning and notice of changes together with the producing team. It needs a producer who agrees.

## Related pages
- [Import a large file from a user in the background and report the bad rows](import-a-large-file-from-a-user.md)
- [Choose how application data reaches a warehouse for reports](move-app-data-to-a-warehouse.md)
- [Build pipeline steps that can run again and fill in past days](build-pipeline-steps-that-can-run-again.md)
- [Check input and data from outside systems](validate-input-at-the-edges.md)

## How it fits together
Our summary, not evidence.
1. Store the input unchanged first, with its source, time and a run number. Protect it and delete it on time, because it can hold private data that you did not expect.
2. Check the shape before the rows. Compare the columns and types with the list you expect. Read columns by name and never by position. Do the same for data from your own systems, and look for repeated rows and an unusual number of rows before the new data replaces the old.
3. Decide the rule for each kind of change. A new column is normally safe to keep and report. A missing column that you use, or a changed type, should stop that table. A rename looks like one missing and one new column.
4. Check each row for required values, types, allowed ranges and codes, and duplicate keys. Do not turn a value that cannot be read into an empty one without counting it.
5. Choose between stopping and setting aside for each table. Set a row aside when the others are still useful without it. Stop when a total would be wrong, such as money, or when rows depend on each other. If you keep serving the last good data, send an alarm on its age, and decide how old it may become before it is worse than none.
6. Set a limit. A few bad rows can wait, but if many rows fail, the source or your code has changed, and the load should stop.
7. Save each rejected row with the rule that failed, a readable message, the source file or request, the time and the version of your code. Keep it where only the people who repair it can read it.
8. Check for less data too. An empty or much smaller result is often a failed request that looks like success. Do not replace a full table with it.
9. Compare the numbers at the end of each run. Rows read must equal rows loaded plus rows set aside plus rows left out by a named rule.
10. Send the message to an owner by name or team, with the number of rows, one example without private data, and what to do. Group equal faults into one message.
11. Repair at the source if possible. Otherwise change your rule, then load the rejected rows again through the same checks. First check that no newer version of the same row has arrived, because an old repaired row must not replace it. Mark each one as repaired or given up, and update the later tables for those days.
12. Agree on a contract for important sources. It names the fields, types, meaning, how fresh the data is, who answers questions, and how long before a change you are told.

## What must stay true
- **No row disappears without a count and a reason.** Without reconciliation, a filter drops every order from a new country, and the report looks normal but is too low.
- **A changed meaning or type cannot enter the clean tables unnoticed.** Without anti-corruption-layer and a check of types, an amount that changes from euros to cents is loaded as a valid number, one hundred times too high.
- **The last good data stays available when a load is refused.** Without a refusal before the write, a partner's empty answer replaces the full table, and every page that uses it is empty.
- **The original input is kept until the repair is finished.** Without a raw copy in etl, a mistake in your own cleaning rule cannot be corrected, because the old values are gone.
- **Loading a repaired row again does not create a second one.** Without idempotent-operations, the repaired file adds all the rows that were already good.
- **A repaired row never replaces a newer version of itself.** Without a comparison of the source's change time in idempotent-operations, last week's corrected address replaces the one that the customer changed yesterday.
- **Rejected rows are looked at within an agreed time.** Without an owner and an alert on dead-letter-queue, rows collect for months, and their raw copies are deleted before anyone asks.

## Tests worth having
- **One bad row:** Load 1,000 rows where one has text in a number field. Expect: Your written rule is followed. Either nothing is loaded, or 999 rows are loaded and one is set aside with its reason.
- **Renamed column:** Rename a column that you use in a copy of the source. Expect: That table stops and the message names both columns. The column is not filled with empty values.
- **New column:** Add a column that you do not know. Expect: The load continues or stops as you decided, and somebody is told. The value is kept in the raw copy.
- **Changed type and unit:** Send a number as text, and then send an amount in another unit. Expect: The type is caught by the shape check. The unit is caught by a range or total check, or you have written down that nothing would catch it.
- **Empty or short answer:** Let the source answer with no rows, and then with half of the normal rows, both with a success status. Expect: The old data stays, and an alert says how many rows were expected.
- **Most rows fail:** Change the date format of the whole file. Expect: The load stops at the limit. It does not fill the store of rejected rows and does not send thousands of messages.
- **Repair and load again:** Correct the rule, then load the rejected rows two times. Expect: Each row is present once, a newer version that arrived in between is kept, the later tables include it, and it is marked as repaired.

## mitodl/ol-data-platform
The data platform of MIT Open Learning. It loads course data from partner APIs, files and databases into tables for reports. License: BSD-3-Clause.

**Limits of this example:** The limit of 80 percent is a fixed number, and the change does not explain it. A source that really shrinks is refused until somebody acts, and a source that loses 15 percent on each load is never refused. New columns are accepted without a check of their meaning. Many other sources in this project have different rules. We read the code and did not run it.

**Code and documents:**
- New columns are allowed, but a changed type stops the load. The comment gives the reason for each choice. https://github.com/mitodl/ol-data-platform/blob/356125f58029/src/ol_dlt/ol_dlt/config.py#L105-L115
- If the new result has less than 80 percent of the last good number of rows, the load stops and the old table stays. https://github.com/mitodl/ol-data-platform/blob/356125f58029/src/ol_dlt/ol_dlt/config.py#L285-L323
- One source that uses both rules when it replaces its tables. https://github.com/mitodl/ol-data-platform/blob/356125f58029/src/ol_dlt/ol_dlt/sources/mitpe/__init__.py#L133-L152

**What the authors wrote** (the part after the quote is our reading):
- 2026-07-10 (pull request, merged): "so an upstream type flip fails the load loudly instead of silently corrupting the raw table underneath dbt's casts" The authors prefer a stopped load to a changed column type, because the later SQL steps convert these columns. https://github.com/mitodl/ol-data-platform/pull/2424
- 2026-07-10 (pull request, merged): "guards against a paginated/CSV fetch silently truncating the table on a transient partial response" A request that returned only some pages looked like a success. These rules came from a review of the code. The text does not say that this fault had happened. https://github.com/mitodl/ol-data-platform/pull/2424
- 2026-11-09 (pull request, closed without a merge on GitHub, comment): "which read 0 rows a night from 2026-05-04 while every sync reported success" Another feed read nothing for almost six months. A maintainer confirmed this when he closed the pull request with a check for it, without merging. The feed had ended, no other table had the fault, and the check was not worth its cost. So this is evidence of the problem and not of a solution. https://github.com/mitodl/ol-data-platform/pull/3143#issuecomment-6745140147

## mozilla/gcp-ingestion
Mozilla's service that receives usage data from Firefox and stores it in BigQuery. License: MPL-2.0.

**Limits of this example:** Messages arrive without a pause from a very large number of browsers, so stopping for one bad message is not possible. A nightly load of one file does not need topics and streams. The specification describes what should happen, and we did not measure how fast rejected messages are repaired.

**Code and documents:**
- Each message is checked against a written schema at the entry. A failure is counted for each type of document, and then passed on as an error. https://github.com/mozilla/gcp-ingestion/blob/f6fb7bac6196/ingestion-beam/src/main/java/com/mozilla/telemetry/decoder/ParsePayload.java#L181-L187
- The rejected message is kept together with the type of error and a readable message. https://github.com/mozilla/gcp-ingestion/blob/f6fb7bac6196/docs/architecture/decoder_service_specification.md#L77-L92
- Unknown fields go into one extra text column. A new column can be filled from it later. https://github.com/mozilla/gcp-ingestion/blob/f6fb7bac6196/docs/architecture/bigquery_sink_specification.md#L76-L84
- The reason for keeping each message in its original form as well. https://github.com/mozilla/gcp-ingestion/blob/f6fb7bac6196/docs/architecture/overview.md#L170-L182

**What the authors wrote** (the part after the quote is our reading):
- 2019-04-30 (issue): "such that error output can be run directly back through the Decoder with updated logic" The team wanted a way back for rejected messages from early on. That is why the original attributes are kept with the error. https://github.com/mozilla/gcp-ingestion/issues/560
- 2019-07-31 (issue, comment): "we should support reprocessing of documents for which we later add a schema" Some rejected data is good data that arrived before the description of it was ready. The issue was closed in 2020 with a comment that running messages again is supported. https://github.com/mozilla/gcp-ingestion/issues/560#issuecomment-516885014
- 2019-12-13 (issue): "if it means we're on the hook for more aggressive purging in the case of incidents" The store of rejected messages can hold sensitive data that should never have been sent. Easy access for debugging makes a later clean-up harder. The issue is still open. https://github.com/mozilla/gcp-ingestion/issues/1030

## catalyst-cooperative/pudl
PUDL, an open collection of cleaned data about the energy system of the United States, made from files that public agencies publish. It chose to stop. License: MIT.

**Limits of this example:** People add new files as a planned update, so stopping costs little. The same rule would block a feed that changes every week and that nobody watches. The list of columns is kept by hand. The project says that this work is tedious.

**Code and documents:**
- An unknown column and a missing column both stop the load, and the message lists the names. https://github.com/catalyst-cooperative/pudl/blob/1d230592c5cc/src/pudl/extract/extractor.py#L350-L369
- The number of rows for each period is compared with a saved list. A missing or extra period is a failure. https://github.com/catalyst-cooperative/pudl/blob/1d230592c5cc/dbt/macros/row_counts_per_partition.sql#L28-L39

**What the authors wrote** (the part after the quote is our reading):
- 2025-09-08 (issue): "The 2025Q1 update for EIA 930 dropped 9 and added 30 columns." Even a public agency changes its files strongly from one quarter to the next. The issue asks for a tool that lists the differences first. It is still open. https://github.com/catalyst-cooperative/pudl/issues/4608
- 2025-05-14 (pull request, merged): "Switch to a FULL OUTER join instead of INNER. Add null checks." The first count check passed although whole years were missing, because it compared only years on both sides. The check itself needs a test with missing data. https://github.com/catalyst-cooperative/pudl/pull/4153

## Lessons
- Give each kind of change its own rule. MIT accepts new columns and stops on a changed type. PUDL stops on both, and a person adds the column.
- Success of the tool is not success of the data. One feed at MIT read nothing for months while every run was green.
- Compare with the last good load before you replace a table. A sharp drop is more often a broken request than a real change.
- Keep a rejected row together with everything you need to run it again. Mozilla needed the original attributes, not only the content.
- A row can be rejected because your description is old. Plan to load such rows again after you update it.
- Treat the store of rejected rows as sensitive. It holds what your checks did not expect.
- A check can be wrong in the same way as the data. Test it with a missing column and a missing period.

## What this does not show
No example shows a written contract between two teams that prevented a fault, so that advice is ours. The advice on limits for bad rows, names of owners and grouped messages is also ours. None of these checks finds a value that is possible but wrong, such as a changed unit, unless you compare totals or ranges. We found no numbers that compare stopping with setting aside.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/handle-bad-records-and-changed-source-data/
