# Upsert

Insert a row, or update it if a row with the same key exists, in one database statement, so that parallel requests and repeated loads do not fail or create duplicates.

Also called: Insert or Update, ON CONFLICT DO UPDATE, ON DUPLICATE KEY UPDATE, MERGE Statement, Create or Update

## Seen in these pages
- [Choose how application data reaches a warehouse for reports](../move-app-data-to-a-warehouse.md): Merges loaded rows into the final table by key. In the PostHog example, a row is replaced only by a newer version when a version column is set.
- [Build pipeline steps that can run again and fill in past days](../build-pipeline-steps-that-can-run-again.md): Replaces rows by key when a whole day cannot be calculated again. It does not remove rows that disappeared.
- [Keep a copy of your data in another team's or company's system up to date](../keep-a-copy-in-another-system-up-to-date.md): The receiver writes by your permanent id, so a repeat does not make a second record.
- [Make a request safe to repeat](../make-a-request-safe-to-repeat.md): Claims the key with "insert, on conflict do nothing" in one statement, when the keys are in the database.
- [Show reports and dashboards without slowing the live application](../reports-without-slowing-the-live-app.md): Writes a prepared row by its key and replaces the old values, so a repeated refresh gives the same result.
- [Change a live database schema without stopping the application](../zero-downtime-schema-change.md): In the Mastodon example, the backfill writes batches with an upsert on a unique key, so it can run again after a crash.

## In a real project: zulip/zulip
A team chat server written in Python and Django, with PostgreSQL.

- What it does: Statistics have one row for each measure, time period and user or channel. One INSERT with ON CONFLICT creates the row or adds to its value.
- Limits: It adds to a value, so running the same statement twice counts twice. Only an upsert that sets a value is safe to repeat.
- The insert and the addition are one statement. https://github.com/zulip/zulip/blob/4351355c35c1/analytics/lib/counts.py#L413-L421
- The key has a column that can be NULL. The tables have separate unique indexes for the two cases, and the statement must name the right one. https://github.com/zulip/zulip/blob/4351355c35c1/analytics/lib/counts.py#L409-L419
- 2024-05-06 (commit): "involved two separate database queries, potentially leading to race conditions" Before, Django's get_or_create was followed by an update. The upsert removed the race and one query. https://github.com/zulip/zulip/commit/1198785c62b9

## Problem
Code often asks "does this row exist?" and then inserts or updates. Between the question and the write, another request can insert the same row. Then one request fails with a unique error, or, without a unique constraint, two rows exist. An import that is started again after a crash has the same problem with every row that it already saved.

## How it works
Put a unique constraint on the columns that identify the row, and let the database decide. In PostgreSQL and SQLite this is INSERT ... ON CONFLICT (key) DO UPDATE. MySQL has ON DUPLICATE KEY UPDATE, and warehouses usually have MERGE. Say exactly which columns an existing row gets, and use DO NOTHING if the first version should stay. When changes can arrive in the wrong order, update only if the new version is newer. Setting a value is safe to repeat. Adding to a value, such as count = count + 1, avoids the race but still counts a repeated request twice.

## Fits when
- Syncing records from another system by its id
- Saving a setting, counter or last-seen time with one row for each key
- Loading a batch that may be sent again

## Leave it out when
- The record must be new, such as a registration; use a plain INSERT with a unique constraint and show the error
- The record must already exist; use UPDATE and check the number of changed rows
- Two people edit the same record and must not lose changes; use optimistic-concurrency-control

## Costs
- Syntax and details differ between databases
- A wrong key silently overwrites another record
- By itself it lets the last writer win, also when that writer has older data

## Instead of it
- [Optimistic Concurrency Control](optimistic-concurrency-control.md): Take that when two people edit an existing record and the second must not silently overwrite the first.

## Often used together in the pages
[Reconciliation](reconciliation.md), [Idempotent Operations](idempotent-operations.md), [Checkpointing](checkpointing.md), [Outbox Pattern](outbox.md), [Data Warehouse](data-warehouse.md), [Denormalization](denormalization.md)
