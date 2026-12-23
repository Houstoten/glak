# Data Warehouse

Bring data from several systems into one separate database built for large analytical queries, so reports agree with each other and do not slow down the applications.

Also called: DWH, Analytics Database, Reporting Database, OLAP Database, Cloud Data Warehouse

## Seen in these pages
- [Choose how application data reaches a warehouse for reports](../move-app-data-to-a-warehouse.md): The separate reporting database that receives the application's data. The page compares the ways to fill it.
- [Show reports and dashboards without slowing the live application](../reports-without-slowing-the-live-app.md): Holds long history and data from several systems, away from the application. See move-app-data-to-a-warehouse.

## In a real project: mozilla/bigquery-etl
The queries and schedules that build Mozilla's reporting tables in Google BigQuery.

- What it does: Usage data from Firefox and other products is in one warehouse. Scheduled SQL builds smaller derived tables from it, such as daily numbers of active users for each country and version.
- Limits: The data is telemetry from installed products, with many derived tables. A company with a few application tables needs far less structure.
- One day of user rows becomes counts for each group. The date is a parameter, so any day can be built again. https://github.com/mozilla/bigquery-etl/blob/8104ed710536/sql/moz-fx-data-shared-prod/firefox_desktop_derived/baseline_active_users_aggregates_v2/query.sql#L26-L37
- The table is divided by day, and a query without a date filter is refused. This limits how much data one query reads. https://github.com/mozilla/bigquery-etl/blob/8104ed710536/sql/moz-fx-data-shared-prod/firefox_desktop_derived/baseline_active_users_aggregates_v2/metadata.yaml#L13-L26

## Problem
The sales report needs orders from the shop, payments from the payment provider and contacts from the CRM. Each system has its own names and ids, and none can join data from the others. Heavy reports on the application database compete with users. The application also overwrites old values, so a question about last year cannot be answered.

## How it works
Copy data from the applications, on a schedule or continuously, into a database made for reading many rows and few columns. Most warehouses store data by column and spread a query over many machines. Keep the raw copy, and build cleaned and joined tables from it with versioned SQL. Define each important number, such as active customer, in one place. People and dashboards read only the prepared tables. The warehouse is a copy, so the applications stay the source of truth, and prepared tables can be built again. A lakehouse is a close variant.

## Fits when
- Reports must join several applications or external services
- Analytical queries disturb the application, also after indexes, summary tables and a read replica
- Questions about past states are common, and the applications do not keep them

## Leave it out when
- The reports come from one application and are few; use its own database with a summary table, or a read-replica
- Users wait for the answer inside the product and need current rows; keep that query in the application database
- Nobody has time to own the pipelines and definitions

## Costs
- It is another system with its own pipelines, access rights, costs and on-call work
- The data is always somewhat old
- Many warehouses charge by data read or by compute time, so a careless query or dashboard can be expensive
- Deletion requests must reach the warehouse too

## Instead of it
- [Read Replica](read-replica.md): Take that when all reports come from one application database and only the load on it is the problem.

## Often used together in the pages
[Denormalization](denormalization.md), [Read Replica](read-replica.md), [Reconciliation](reconciliation.md), [Upsert](upsert.md), [Streaming Pipeline](streaming-pipeline.md), [Change Data Capture (CDC)](change-data-capture.md)
