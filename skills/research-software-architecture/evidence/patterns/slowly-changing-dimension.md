# Slowly Changing Dimension

Decide for each descriptive column in reporting data whether a change replaces the old value or adds a new row with a period of validity, so that reports about the past can stay correct.

Also called: SCD, SCD Type 2, Type 2 Dimension, Historized Table, dbt Snapshot, Valid From and Valid To

## In a real project: cal-itp/data-infra
The data pipelines and BigQuery warehouse of the California Integrated Travel Project, with data about public transport.

- What it does: Organizations, services and timetable files keep one row for each version, with _valid_from, _valid_to and _is_current. The key of a version is made from the source id and the start time.
- Limits: Versions come from daily copies, so changes within one day are not seen. A source that disappears and returns needed extra logic.
- Each version has its own key, and the source id stays beside it. https://github.com/cal-itp/data-infra/blob/9e2b0236afe2/warehouse/models/intermediate/transit_database/dimensions/int_transit_database__organizations_dim.sql#L28-L31
- The case that the usual logic does not cover. https://github.com/cal-itp/data-infra/blob/9e2b0236afe2/warehouse/models/mart/gtfs/dim_schedule_feeds.sql#L71-L74
- 2026-05-08 (pull request, merged): "Each VP row's join uses the dim record valid at that row's" Reports had filtered on the current version, and older rows disappeared from the result. The join now uses the period in which each version was valid. https://github.com/cal-itp/data-infra/pull/5287
- 2023-03-01 (pull request, merged): "where a feed "goes dark" for a bit and then comes back with different data" The old version was shown as valid during the days when the source was missing. Now it ends at the first failed download. https://github.com/cal-itp/data-infra/pull/2337

## Problem
A customer moves from the north to the south region in June. The application stores only the present region. A report for March now counts the old sales in the south, and last quarter's numbers change although nothing was sold. The opposite can also be wanted. After a spelling mistake is corrected, all old reports should show the corrected name.

## How it works
Choose a type for each column. Type 1 overwrites the value and keeps no history. Type 2 closes the present row and adds a new one. The table then has several rows for one customer, each with valid_from, valid_to and often is_current. Each version gets its own key. A sale stores the key of the version that was valid when it happened, or is joined by the customer id and the date. If the source keeps no history, the pipeline compares the source with the last known version on a schedule, as dbt snapshots do. Use type 1 unless a report really needs the past value.

## Fits when
- Reports group past events by something that changes, such as region, price group, plan or sales owner
- Somebody must be able to show what was known on a certain date

## Leave it out when
- Reports need only present values; overwrite them (type 1)
- One event must remember one value; copy it into the event row, such as the price on an order line
- The value changes many times a day; store it as events or measurements in a fact table
- You need to know who changed what in the application; use an audit-log

## Costs
- The table has several rows for one thing, and a careless join counts facts more than once
- History starts on the day you begin. Earlier states cannot be recovered
- Old personal data stays in closed rows and must be included in deletions
