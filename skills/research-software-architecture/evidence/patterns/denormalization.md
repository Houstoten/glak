# Denormalization

Store a copy or a precomputed result next to the row that needs it, so that a frequent read avoids joins and counts, and accept the work of keeping the copy correct.

Also called: Denormalized Table, Duplicated Column, Counter Cache, Precomputed Column, Redundant Data for Reads

## Seen in these pages
- [Choose how application data reaches a warehouse for reports](../move-app-data-to-a-warehouse.md): In the Cal.com example, a prepared table with copied booking data makes reports fast inside the application's own database.
- [Show reports and dashboards without slowing the live application](../reports-without-slowing-the-live-app.md): Stores a copy of the needed fields in one report row for each order, so a report does not join many tables.

## In a real project: mastodon/mastodon
The social network server behind mastodon.social and thousands of other servers.

- What it does: Stores the number of posts, followers and followed accounts for each account, instead of counting rows for each profile view. The counters have their own small table, and one SQL statement changes them.
- Limits: The counters can still become wrong. The code shows zero if a stored value is negative.
- The database adds to the stored value in an upsert, so parallel changes do not overwrite each other. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/models/concerns/account/counters.rb#L53-L75
- Protection for the reader against a counter that went below zero. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/models/account_stat.rb#L27-L37
- 2018-11-18 (pull request, merged): "By extracting it to a table with only a few columns, updates can run faster" The counters were first columns of the wide accounts table. Every post rewrote such a row, so they moved out. https://github.com/mastodon/mastodon/pull/9295
- 2021-03-19 (pull request, merged): "using upserts to avoid the convoluted and broken ruby-based handling of race conditions" Changing the counter in application code failed when several processes did it at once. The database now does it in one statement. The author called the change a proof of concept at first. https://github.com/mastodon/mastodon/pull/15913

## Problem
In a normalized schema each fact is stored once, and queries join tables to put facts together. That is right for most data. But a page that shows 50 posts with author name, number of comments and time of the last reply may need several joins and a count for each post.

## How it works
Keep the normalized tables as the source of truth and add one redundant value for one measured read: a counter such as comments_count, a copied name, or a wide table that is ready for a report. Choose exactly one place that updates the copy: the same transaction as the change, a database trigger, or a background job when some delay is acceptable. Write down how old the copy may be. Provide a job that calculates it again from the source, because some path will miss an update one day. A value that must stay as it was, such as the price on a paid order, is not denormalization.

## Fits when
- A measured, frequent query is slow because of joins or counts, and indexes did not solve it
- The value is read much more often than it changes
- You must sort or filter a long list by a calculated value

## Leave it out when
- The query has not been measured, or lacks an index; first add the index and remove N+1 queries (one extra query per row)
- The database can keep the result for you; use a materialized-view or a generated column
- The value changes about as often as it is read
- A wrong value is dangerous, such as an account balance, and there is no check against the source

## Costs
- The copy can differ from the source after a bug, a manual SQL change or a missed path
- Each write does more work, and changing one name can mean updating millions of rows
- Personal data is now in more places that a deletion must reach

## Instead of it
- [Materialized View](materialized-view.md): Take that when the database can build the result again on a schedule and some delay is acceptable.

## Often used together in the pages
[Data Warehouse](data-warehouse.md), [Read Replica](read-replica.md), [Reconciliation](reconciliation.md), [Upsert](upsert.md), [Streaming Pipeline](streaming-pipeline.md), [Change Data Capture (CDC)](change-data-capture.md)
