# Data Contract

Write down and check automatically what a dataset promises to its users, such as columns, meaning, quality, freshness and owner, so a change at the source does not break them silently.

Also called: Dataset Contract, Dataset Interface, Model Contract, Producer-Consumer Data Agreement

## Seen in these pages
- [Share one database, or let each part own its data](../share-a-database-or-own-the-data.md): Says which columns other parts and reports may rely on, and what happens before they change.
- [Handle bad records and source data that changes](../handle-bad-records-and-changed-source-data.md): Writes down fields, types, meaning and notice of changes together with the producing team. It needs a producer who agrees.
- [Keep a copy of your data in another team's or company's system up to date](../keep-a-copy-in-another-system-up-to-date.md): Writes down fields, empty and missing values, versions, deletes, limits and confirmations.

## In a real project: mozilla-services/mozilla-pipeline-schemas
The JSON Schemas for all data that Firefox and other Mozilla products send to Mozilla's data pipeline.

- What it does: Each type of message has a schema in one repository, changed by pull request. The pipeline checks incoming data against it, and the schemas also define the warehouse tables.
- Limits: The contract covers structure and handling rules, stored as metadata. The files we read do not promise freshness or a support time.
- One file is both the check and the description of how the data is handled. https://github.com/mozilla-services/mozilla-pipeline-schemas/blob/dbf7600ccade/README.md#L6-L8
- Each schema has example messages that must pass or fail, and they run as tests. https://github.com/mozilla-services/mozilla-pipeline-schemas/blob/dbf7600ccade/README.md#L70-L72
- 2026-06-25 (pull request, merged): "extraneous key [session_sample_rate] is not permitted" A sender added a field before the contract had it, and the check rejected the data. The contract must change first. https://github.com/mozilla-services/mozilla-pipeline-schemas/pull/874
- 2019-09-24 (pull request, merged): "I noticed there are several validation errors on" A rule for the version text was too strict for real data and was made looser. Watch the errors, because the contract can be wrong too. https://github.com/mozilla-services/mozilla-pipeline-schemas/pull/415

## Problem
An application team renames a column or changes a status value. For them it is an internal detail. But a pipeline copies that table to the warehouse, and a finance report and a model depend on it. The job fails at night, or worse, it runs and the numbers are wrong.

## How it works
Treat a shared dataset like a public API. The team that produces it publishes a small file in version control with the columns and types, what one row and each field mean, rules such as unique or not empty, how fresh the data is, how long it is kept, and who to ask. Checks use this file: in the producer's CI, to find breaking changes before they are merged, and in the pipeline, to stop or set aside data that does not match. A breaking change needs a new version and a time in which both exist. Only the agreed dataset is promised. The internal tables behind it may change freely.

## Fits when
- Another team or an important report depends on data that your team produces
- Pipelines have failed or given wrong numbers because of changes at the source

## Leave it out when
- One team owns both source and reports; tests for unique, not empty and accepted values in the pipeline are enough
- The dataset is an experiment without fixed users
- The interface is an HTTP API; use an API specification and consumer-driven-contract-testing

## Costs
- Producers do extra work, and most of the benefit goes to others. Without support from management it is often dropped
- A contract too early fixes a model that should still change
- Checks on large tables cost compute time

## Often used together in the pages
[Expand-Contract Migration](expand-contract-migration.md), [Outbox Pattern](outbox.md), [Reconciliation](reconciliation.md), [Dead Letter Queue](dead-letter-queue.md), [Bounded Context](bounded-context.md), [Database per Service](database-per-service.md)
