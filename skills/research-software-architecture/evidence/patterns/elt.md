# ELT (Extract, Load, Transform)

Load source data into the warehouse almost unchanged and transform it there with SQL, so that a changed rule can be applied to all history without asking the source again.

Also called: Extract-Load-Transform, Load First, Transform Later, In-Warehouse Transformation, dbt Pipeline

## Seen in these pages
- [Choose how application data reaches a warehouse for reports](../move-app-data-to-a-warehouse.md): Raw rows are loaded into a staging table first and are then merged into the final table inside the warehouse.
- [Build pipeline steps that can run again and fill in past days](../build-pipeline-steps-that-can-run-again.md): The usual form with a warehouse. Loads the raw data first and changes it there with SQL, so a step can be built again without asking the source.

## In a real project: cal-itp/data-infra
The data pipelines and BigQuery warehouse of the California Integrated Travel Project, with data about public transport.

- What it does: Airflow jobs store the raw data and change only what BigQuery needs to read it. All other transformation is SQL, run by dbt inside the warehouse.
- Limits: The raw data stays in files, which BigQuery reads as external tables. A small step before loading still converts files and renames columns that BigQuery does not accept.
- The rule that keeps logic out of the loading step. https://github.com/cal-itp/data-infra/blob/9e2b0236afe2/docs/architecture/data.md#L16
- The authors' reason for keeping raw data, usually without an end date. https://github.com/cal-itp/data-infra/blob/9e2b0236afe2/docs/architecture/data.md#L139

## Problem
A classic pipeline cleans and combines data on its own server before loading it (ETL). When a business rule changes, or a bug is found, the original data is no longer there, and the source may have changed or deleted it.

## How it works
Split the work in two. First copy each source into a raw area of the warehouse, with only the changes that loading needs, plus the load time. Then build cleaned, joined and summarized tables from it with SQL that runs in the warehouse. Keep this SQL in version control with tests, and let a tool such as dbt work out the order from the references between tables. Each step replaces or merges its output, so it can run again safely. To change a rule, change the SQL and build the tables again. This works when the warehouse is strong enough for the transformations.

## Fits when
- The target is a warehouse or lakehouse with enough compute
- Rules change often, or you do not know all questions yet
- Ready connectors can copy your sources

## Leave it out when
- One application database serves the reports; a view or materialized-view in it needs no pipeline
- Data must be masked or filtered before it may enter the target; use etl for that part
- The target is a small operational database that cannot carry heavy transformations; use etl

## Costs
- Personal or secret data reaches the warehouse before any cleaning
- Transformations use paid warehouse compute, and many small models that rebuild each hour add up
- Easy SQL models multiply, and without owners nobody knows which table is the right one

## Instead of it
- [ETL (Extract-Transform-Load)](etl.md): Take that when data must be masked, filtered or reduced before it may enter the target.

## Often used together in the pages
[Checkpointing](checkpointing.md), [ETL (Extract-Transform-Load)](etl.md), [Reconciliation](reconciliation.md), [Upsert](upsert.md), [Idempotent Operations](idempotent-operations.md), [Streaming Pipeline](streaming-pipeline.md)
