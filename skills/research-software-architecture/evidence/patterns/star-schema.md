# Star Schema

Arrange reporting data as fact tables that hold events and numbers, surrounded by dimension tables that describe them, so that reports are simple to write and give consistent results.

Also called: Dimensional Model, Fact and Dimension Tables, Kimball Model, Dimensional Modeling

## In a real project: cal-itp/data-infra
The data pipelines and BigQuery warehouse of the California Integrated Travel Project, with data about public transport.

- What it does: The reporting tables are split into facts (fct_) and dimensions (dim_). The fact table of scheduled trips is built from dimensions for trips, routes and datasets, and holds their keys and the numbers for each trip.
- Limits: This fact table also copies many descriptive columns, such as the route name, so many reports need no join. A strict star schema would leave them in the dimension.
- The daily service index is joined to the trip and route dimensions. https://github.com/cal-itp/data-infra/blob/9e2b0236afe2/warehouse/models/mart/gtfs/fct_scheduled_trips.sql#L153-L168
- The meaning of one row (the grain) is written down for the readers of the table. https://github.com/cal-itp/data-infra/blob/9e2b0236afe2/warehouse/models/mart/gtfs/_mart_gtfs_fcts.yml#L1932-L1941
- 2023-06-23 (issue): "in a way that avoids breaking any downstream workflows" Renaming one fact table needed a plan with its users. The new table ran beside the old one first. Names in a shared model are part of its interface. https://github.com/cal-itp/data-infra/issues/2639

## Problem
Application tables are designed for saving orders, not for analysing them. A question such as revenue by region and month needs many joins, and each analyst joins a little differently. Some joins repeat rows, so sums become too high and nobody notices. Reporting tools cannot guess which table to count and which to filter by.

## How it works
Separate what happened from what describes it. A fact table has one row for each event or measurement, such as one order line. It holds numbers and keys. A dimension table has one row for each thing, such as a customer, product or date. It holds the names and groups that people filter by. First state the grain, which means what exactly one fact row stands for, and keep every row and number at that grain. Every query then has the same form: join facts to a few dimensions, filter and group by the dimensions, sum the facts.

## Fits when
- Several reports or people ask different questions about the same events
- A reporting tool such as Power BI, Tableau, Looker or Metabase reads the data

## Leave it out when
- There are one or two reports; one wide table or a view for each is simpler
- The tables serve the application's own transactions; keep them normalized
- The sources change shape each week and the questions are not clear yet

## Costs
- Someone must design the model and maintain the pipeline that builds it
- A mistake in the grain gives wrong totals without any error
- It fits reports, not the daily writes of an application
