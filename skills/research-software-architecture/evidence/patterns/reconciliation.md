# Reconciliation

Compare two records of the same facts, in two stores or in ours and a provider's, and repair or report every difference.

Also called: Data Reconciliation, Out-of-Band Validation, Anti-Entropy Check

## Seen in these pages
- [Keep all data in one relational database, or move some of it to a different kind of store](../choose-where-to-store-data.md): Compares the second store with the main one and repairs what is missing or should be gone.
- [Choose how application data reaches a warehouse for reports](../move-app-data-to-a-warehouse.md): Compares counts and totals between source and warehouse, and reports missing rows.
- [Absorb a flood of messages without losing any or blocking normal work](../absorb-a-flood-of-messages.md): Compares the ids in the source (an outbox table, a file) with the results.
- [Fill or copy a large live table safely](../backfill-a-large-table.md): Prove that no row is missing or different before anything depends on the result. Needed when you copy into another table or store. For a new column, counting the rows that are still empty is enough.
- [Build a dataset for training or fine-tuning a model, and know when it is good enough](../build-a-dataset-for-training-a-model.md): Compares rows in, kept and removed, for each reason, source and split.
- [Build pipeline steps that can run again and fill in past days](../build-pipeline-steps-that-can-run-again.md): Needed when a wrong number is costly. Tests for missing days and duplicate keys come first. Compares row counts, keys and totals with the source, for each day, so that a gap is found by a test and not by a reader.
- [Delete everything about a user or customer, in every store, and be able to show it](../delete-a-users-data-completely.md): Counts what is left in each store after the deletion, and keeps the request open until the count is zero or a person accepts the rest.
- [Handle bad records and source data that changes](../handle-bad-records-and-changed-source-data.md): Checks that rows read equal rows loaded plus rows set aside, and compares totals with the source.
- [Take in a stream of events and count each one once, even after crashes and resends](../ingest-events-without-double-counting.md): Compares accepted, stored, repeated and rejected counts, to reveal silent loss or double counting.
- [Keep a copy of your data in another team's or company's system up to date](../keep-a-copy-in-another-system-up-to-date.md): Finds differences by comparison, or repairs them by a regular full resend.
- [Keep parallel jobs, their data and their costs apart](../keep-parallel-jobs-and-their-costs-apart.md): Compares the recorded cost of a day with the bill of the provider and shows missing records.
- [Keep a search index in step with the database without losing or reversing changes](../keep-search-in-sync-with-the-database.md): Regularly compares ids and versions in both stores, then queues repairs for missing, old and leftover documents.
- [Know when an item that passes through several services is finished](../know-when-an-item-is-finished-across-services.md): Compares two places by item id. Needed when a second place keeps a copy.
- [Measure what each item, request or customer costs](../measure-what-each-item-or-customer-costs.md): Compares the rows with the provider's bill and shows the difference as its own line.
- [Take a payment or order and reliably tell other services](../pay-and-notify.md): Finds payments left pending or unknown, asks the provider for the real result, and applies it through the normal transition code.
- [Stop two users from booking the same thing or overwriting each other's changes](../prevent-double-booking-and-lost-edits.md): Finds payments without a valid booking, so they are refunded or handled by a person.
- [Accept webhooks from another company without losing, faking or repeating them](../receive-webhooks-safely.md): Asks the provider for the current status, to cover callbacks that never arrive or cannot be verified.
- [Replace a legacy module without a big-bang switch](../replace-a-legacy-module-gradually.md): Required when the module stores data. Copies old records and checks the new store before it becomes authoritative.
- [Show reports and dashboards without slowing the live application](../reports-without-slowing-the-live-app.md): Needed as soon as you store prepared totals. Compares them with the original rows and repairs the days that differ.
- [Split data across servers and move it safely](../shard-and-rebalance.md): Compare the part at the old and the new owner before the old copy is deleted.
- [Upgrade a major framework version or replace a dead dependency](../upgrade-a-framework-or-replace-a-dependency.md): Compares old and new results or databases before the old one is removed.
- [Keep an application usable without a connection and send the changes later](../work-offline-and-sync-later.md): Compares device and server from time to time and repairs differences that single changes missed.
- [Generate and deliver scheduled reports written by an LLM](../write-scheduled-reports-with-an-llm.md): Compares promised with delivered reports, so that a missing one is noticed.
- [Change a live database schema without stopping the application](../zero-downtime-schema-change.md): Compare old and new data, and repair differences, before reads switch and again before the old shape is dropped.

## Problem
Two systems hold the same facts and are updated separately: an old and a new table, a database and its search index, or our payments and the bank's. A lost message, a crash after a timeout, a manual fix or a bug makes them disagree. Neither system reports an error, because each is consistent on its own.

## How it works
On a schedule, or before a migration step, read both sides for a defined range, match records by a stable key, and look for three kinds of difference: missing here, missing there, and different values. Read again after a delay to drop changes that were only in flight. Decide in advance which side is right for each field. Repair through the normal write path, and send what the rules cannot decide to a person. Finish with a result: range covered, records compared, differences found, repaired and open. For two stores that you own, one is normally the source and the other is repaired from it.

## Fits when
- Before reads move to a copied or dual-written store, and before the old one is dropped
- Money, stock or access rights are recorded both here and at a provider
- Calls to a provider can time out, or its callbacks can be lost
- A derived store, such as a search index, must not stay wrong for longer than a known time

## Leave it out when
- Both facts are in one database for good; use a constraint or one transaction. A migration still needs the check
- The other side cannot be read or listed; only idempotent-operations and stored replies help there

## Costs
- Differences exist until the next run, so it does not replace correct writes
- Full comparisons are expensive, and live data makes exact comparison hard

## Instead of it
- [Reconciliation Loop](reconciliation-loop.md): Keep a system in its declared state by repeatedly comparing what is wanted with what exists and taking the next small step to close the difference.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Dead Letter Queue](dead-letter-queue.md), [Outbox Pattern](outbox.md), [Checkpointing](checkpointing.md), [Retry](retry.md), [Optimistic Concurrency Control](optimistic-concurrency-control.md)
