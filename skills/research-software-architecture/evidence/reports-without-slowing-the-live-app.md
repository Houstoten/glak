# Show reports and dashboards without slowing the live application

Give users and staff reports with totals, trends and long lists from business data. The pages open in acceptable time, normal work in the application stays fast, the numbers agree with each other, and the reader can see how fresh they are.

## In short

**Usual way:** Most applications begin with direct queries on their own database, then add an index and a short cache. That order is our judgement, because we found no survey about it. When reports become heavy, a read copy and prepared totals in the same database are the usual next steps, and database makers describe both for this purpose. The sign that you need them is a good query that is still slow for the largest customer.

**Simpler option:** Query the application database directly. Filter by customer and date, add an index for that filter, let the database do the counting, require a date range, and set a time limit for report queries only. Keep the finished result for some minutes and show its time. This is enough for most applications for a long time. Go further when a well-written query is still too slow for the largest customer, or when reports measurably slow down other work.

**Too much when:** The report is a list of recent rows with a good filter. Paging and an index are enough. See paginate-large-lists. One slow query is the whole problem. Fix it first. See find-and-fix-slow-queries.

**Traps:**
- **A report cannot make normal pages slow or unavailable.** Without timeout and bulkhead, five people open a yearly report on Monday morning, use all database connections, and customers cannot pay.
- **Two reports with the same name for a number show the same value for the same period.** Without one shared definition, checked by reconciliation, the tax report uses the order date and the sales report uses the payment date, and the bookkeeper trusts neither.
- **A reader can see how old the data is.** Without the time of the last refresh from scheduled-jobs on the page, a stopped refresh looks like a day without sales.
- **A report never includes rows of another customer or rows the viewer may not see.** Without tenant-isolation in the query and in the key of caching, an administrator's saved report is shown to a user with fewer rights.

**Try first:** Open each report for the largest customer and the longest allowed range, while a load test runs normal pages. Expect: Normal pages stay within their usual time. The report finishes or stops at its limit with a clear message.

**Sources:**
- Working with DB instance read replicas, Amazon RDS documentation: "you might want business reporting queries to run against a read replica, rather than your production DB instance" https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html
- A team of three developers at Cloudflare, a large network company, 2025: The team began with plain PostgreSQL tables, although the company had a special analytics database, and released in under four months. When tables had billions of rows, long reports for large customers became slow. Prepared totals made some queries up to 1000 times faster. Each new column meant more such tables, so later they used a PostgreSQL extension that fills them. https://blog.cloudflare.com/timescaledb-art/
- chatwoot/chatwoot: The usual first form, a direct query. All reports go through this one place, so another source can be added later. https://github.com/chatwoot/chatwoot/blob/be0edf5b3306/app/services/reports/data_source.rb#L8-L13
- woocommerce/woocommerce: Each order has one prepared row, and a new import replaces it. Importing twice gives the same row. https://github.com/woocommerce/woocommerce/blob/5d57991eada1/plugins/woocommerce/src/Admin/API/Reports/Orders/Stats/DataStore.php#L538-L559
- discourse/discourse: Report queries run read-only and stop after 20 seconds. Normal pages are not affected by this limit. https://github.com/discourse/discourse/blob/6693a3b5545d/app/models/report.rb#L267-L276

## Fits when
- A report or dashboard page is slow, stops with a timeout, or makes other pages slow.
- Totals over months or years are calculated from single rows each time somebody opens the page.
- Large customers have many more rows than others, and their reports disturb everyone.

## Too much when
- The report is a list of recent rows with a good filter. Paging and an index are enough. See paginate-large-lists.
- One slow query is the whole problem. Fix it first. See find-and-fix-slow-queries.
- One person needs a number once. Run a careful query with a time limit on a copy.

## Simpler option
Query the application database directly. Filter by customer and date, add an index for that filter, let the database do the counting, require a date range, and set a time limit for report queries only. Keep the finished result for some minutes and show its time. This is enough for most applications for a long time. Go further when a well-written query is still too slow for the largest customer, or when reports measurably slow down other work.

## What most teams do
Most applications begin with direct queries on their own database, then add an index and a short cache. That order is our judgement, because we found no survey about it. When reports become heavy, a read copy and prepared totals in the same database are the usual next steps, and database makers describe both for this purpose. The sign that you need them is a good query that is still slow for the largest customer.

**The examples below:** Chatwoot shows the usual start with direct queries. Discourse adds a time limit, a cache and some daily totals. WooCommerce goes further and keeps complete report tables, because sales reports are part of the product.
- Working with DB instance read replicas, Amazon RDS documentation (official docs): "you might want business reporting queries to run against a read replica, rather than your production DB instance" Reports are one of the named uses of a read copy in a widely used cloud database. https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_ReadRepl.html
- Materialized views, PostgreSQL documentation (official docs): "the data is not always current; yet sometimes current data is not needed" PostgreSQL has prepared results built in. It explains them with a table of sales, and names old data as the price. https://www.postgresql.org/docs/current/rules-materializedviews.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **A team of three developers at Cloudflare, a large network company, 2025:** The team began with plain PostgreSQL tables, although the company had a special analytics database, and released in under four months. When tables had billions of rows, long reports for large customers became slow. Prepared totals made some queries up to 1000 times faster. Each new column meant more such tables, so later they used a PostgreSQL extension that fills them. "we used a cron job that was periodically running custom aggregation queries for all pre-aggregate tables" **For you:** Start in the database that you know, limit the time range, and add prepared totals only when large customers wait. Most small products never reach billions of rows. https://blog.cloudflare.com/timescaledb-art/
- **Hex, a company with a data analysis product, 2022:** Hex copied data from its live PostgreSQL to a warehouse for reports. The copy tool lost its connection, so the database kept all changes for it until the disk was full. The product was down for about 2 hours 40 minutes. The alert on free space had been switched off. "if your Fivetran sync ever goes down, the WAL will grow continuously and unboundedly" **For you:** Moving reports to another store does not remove the risk for the live database. Set a limit on the changes that it keeps for a reader, and alert on free disk space and on a stopped copy. https://hex.tech/blog/we-took-down-production/

## Patterns in it
- [Composite Index](patterns/composite-index.md): Lets the database read only one customer's rows for the chosen period.
- [Timeout](patterns/timeout.md): Ends a report query after a fixed time, so it cannot hold a connection and other resources for long.
- [Caching](patterns/caching.md) (optional): Keeps a finished report for a short time, so that ten viewers cause one calculation. The key holds everything that changes the answer, also the rights of the viewer.
- [Read Replica](patterns/read-replica.md) (optional): Moves report queries to a copy of the database. The copy is a little behind. See read-replicas-without-stale-reads.
- [Materialized View](patterns/materialized-view.md) (optional): Stores prepared totals, for example one row for each customer and day, so a report reads hundreds of rows and not millions.
- [Scheduled Jobs](patterns/scheduled-jobs.md) (optional): Refreshes prepared tables and saved reports in the background, away from user requests.
- [Bulkhead](patterns/bulkhead.md) (optional): Gives reports their own small number of connections and workers, so normal requests always have some left.
- [Rate Limiting](patterns/rate-limiting.md) (optional): Limits how many heavy reports and exports one customer can run at the same time.
- [Tenant Isolation](patterns/tenant-isolation.md): Puts the customer filter in every report query, prepared table and saved result. An application for one company needs only the rights of the viewer here.
- [Denormalization](patterns/denormalization.md) (optional): Stores a copy of the needed fields in one report row for each order, so a report does not join many tables.
- [Upsert](patterns/upsert.md) (optional): Writes a prepared row by its key and replaces the old values, so a repeated refresh gives the same result.
- [Data Warehouse](patterns/data-warehouse.md) (optional): Holds long history and data from several systems, away from the application. See move-app-data-to-a-warehouse.
- [Reconciliation](patterns/reconciliation.md) (optional): Needed as soon as you store prepared totals. Compares them with the original rows and repairs the days that differ.

## Related pages
- [Choose how application data reaches a warehouse for reports](move-app-data-to-a-warehouse.md)
- [Find out why a page or query is slow and cut database calls](find-and-fix-slow-queries.md)
- [Let clients page through a large, changing list](paginate-large-lists.md)
- [Shed load under pressure](shed-load-under-pressure.md)

## How it fits together
Our summary, not evidence.
1. Write down for each report who reads it, which decision it supports, how old it may be, and the exact meaning of each number. For example, "sales" needs a rule for tax, refunds, cancelled orders and the date that counts.
2. Measure first. Find the slow query, its plan, and the size of the largest customer. Test with data of that size.
3. Improve the direct query. Require a date range with a maximum, count in the database, and never load all rows into the application.
4. Set the time limit and a separate small group of connections for reports. When the limit is reached, show a clear message and offer a shorter range or a file later. Set the limit for the one transaction only. A limit that stays on a shared connection later stops normal pages or migrations.
5. Save the finished result if several people open the same report. Build the key from report, filters, dates, language and access rights.
6. Move to a read copy when the queries are good but there are too many of them. Long queries on a copy can be cancelled by the database, and the copy needs its own time limit too.
7. Prepare a table with daily totals when old data is read again and again. Store counts and sums, not averages, because averages of several days cannot be added. Counts of different people cannot be added either, and neither can amounts in different currencies.
8. Calculate each day again from the original rows and replace it. If you add each new event to a total instead, a repeated or lost event stays wrong until you rebuild the day.
9. Plan late changes. A refund or a corrected order changes an old day, so refresh by the time of change, not only yesterday.
10. Fill the prepared table for old days before anyone reads it. Compare it with the direct query for some customers, and then switch. Keep the direct query for a while as a way back.
11. If you use a materialized view in PostgreSQL, refresh it with CONCURRENTLY, which needs a unique index. A plain refresh can block everyone who reads it.
12. Show "data until" on the page, taken from the last successful refresh. Show failed refreshes to your team. Use the live rows where a person acts on one order.
13. Move to a separate store only when you need data from several systems, long history or free exploration. See move-app-data-to-a-warehouse. If a tool copies changes from PostgreSQL, watch it: when it stops, the database keeps its change log for it and can fill the live disk. Set a limit for this log and an alarm.

## What must stay true
- **A report cannot make normal pages slow or unavailable.** Without timeout and bulkhead, five people open a yearly report on Monday morning, use all database connections, and customers cannot pay.
- **Two reports with the same name for a number show the same value for the same period.** Without one shared definition, checked by reconciliation, the tax report uses the order date and the sales report uses the payment date, and the bookkeeper trusts neither.
- **A reader can see how old the data is.** Without the time of the last refresh from scheduled-jobs on the page, a stopped refresh looks like a day without sales.
- **A report never includes rows of another customer or rows the viewer may not see.** Without tenant-isolation in the query and in the key of caching, an administrator's saved report is shown to a user with fewer rights.
- **Prepared totals can be thrown away and built again from the original rows.** Without the original rows behind materialized-view, one mistake in the counting rule stays in the history forever.
- **One very large customer cannot use all the capacity for reports.** Without rate-limiting for each customer, one script that asks for exports delays everyone's dashboard.

## Tests worth having
- **Largest customer:** Open each report for the largest customer and the longest allowed range, while a load test runs normal pages. Expect: Normal pages stay within their usual time. The report finishes or stops at its limit with a clear message.
- **Same number in two places:** Compare totals of all reports that show the same number, with refunds, cancelled orders and a time zone other than UTC in the test data. Expect: They are equal, or the page explains the difference.
- **Refresh stopped:** Stop the background refresh for a day. Expect: The page shows the old time, the team gets an alert, and after the restart the missed changes are included.
- **Old day changes:** Refund an order from last month. Expect: The agreed day changes in every report after the next refresh.
- **Refresh runs twice:** Run the refresh for one day two times, and at the same moment as new events arrive. Expect: The totals equal a count of the original rows.
- **Different viewers:** Open the same report as an administrator, a user with fewer rights and a user of another customer. Expect: Each one sees only their own data, also when the saved result is used.
- **Midnight and summer time:** Create rows shortly before and after midnight in the customer's time zone, and on the day the clocks change. Expect: Each row is on the right local day exactly once.

## chatwoot/chatwoot
Chatwoot, a customer support application. Its reports show answer times and solved conversations for each company, agent and inbox. License: MIT, except for the enterprise directory.

**Limits of this example:** The table with daily totals is written, but in the version we read every report still uses the original rows. The change that would read the new table (13797) was still open on 2026-12-23, nine months after the writing began, so this example does not prove that the totals make reports faster. New events are added to a total, so a repeated event would be counted twice until the day is built again. We read the code and did not run it.

**Code and documents:**
- The usual first form, a direct query. All reports go through this one place, so another source can be added later. https://github.com/chatwoot/chatwoot/blob/be0edf5b3306/app/services/reports/data_source.rb#L8-L13
- The prepared totals use the company's own time zone to decide the day. They are collected before anyone reads them. https://github.com/chatwoot/chatwoot/blob/be0edf5b3306/app/services/reporting_events/rollup_service.rb#L22-L31
- The repair deletes and builds a complete day in one transaction. A comment warns that counts of different conversations cannot be added up. https://github.com/chatwoot/chatwoot/blob/be0edf5b3306/app/services/reporting_events/backfill_service.rb#L10-L35

**What the authors wrote** (the part after the quote is our reading):
- 2026-02-11 (pull request, closed without a merge on GitHub): "eventually time out, or take 30+ seconds to render" The reason for daily totals. This pull request was closed, and the work continued in three smaller ones. It claims at least ten times more speed for long periods, but shows no measurement that we could check. https://github.com/chatwoot/chatwoot/pull/13518
- 2026-03-19 (pull request, merged): "Nothing reads from this table yet." The first part, which was merged, only writes the totals. Our reading is that this gives time to compare them with the old reports without a risk for users. https://github.com/chatwoot/chatwoot/pull/13796
- 2025-09-03 (pull request, merged): "There was a fundamental difference in how resolution counts were calculated between the agent summary and timeseries reports" Two reports counted the same word in two ways, and users noticed. The fix chose one meaning for both. https://github.com/chatwoot/chatwoot/pull/12261
- 2025-09-04 (pull request, merged): "not just the specific account being queried" The day after, a missing customer filter was found in the same reports. For an agent who worked in several accounts, the report counted the solved conversations of all of them. https://github.com/chatwoot/chatwoot/pull/12370

## woocommerce/woocommerce
WooCommerce, a shop plugin for WordPress. Its sales reports read extra tables that background jobs fill from the orders. License: GPL-3.0.

**Limits of this example:** The tables are in the same database as the shop, so heavy report queries still compete with sales. New shops get updates in batches, while older shops keep an update after each order unless they change the setting. The project still corrects totals in 2026, so prepared tables need lasting care.

**Code and documents:**
- Each order has one prepared row, and a new import replaces it. Importing twice gives the same row. https://github.com/woocommerce/woocommerce/blob/5d57991eada1/plugins/woocommerce/src/Admin/API/Reports/Orders/Stats/DataStore.php#L538-L559
- The batch import remembers the change time and the id of the last order, because many orders can have the same time. https://github.com/woocommerce/woocommerce/blob/5d57991eada1/plugins/woocommerce/src/Internal/Admin/Schedulers/OrdersScheduler.php#L36-L57
- The reports page can ask for the time of the last import, the next one, and the number of orders that failed. https://github.com/woocommerce/woocommerce/blob/5d57991eada1/plugins/woocommerce/src/Admin/API/AnalyticsImports.php#L107-L131

**What the authors wrote** (the part after the quote is our reading):
- 2025-10-30 (pull request, merged): "10,000+ ActionScheduler actions in the queue" One background job for each order change was too much for busy shops. The author also names locks in the database and late data. The new way is one batch job, by default every 12 hours. https://github.com/woocommerce/woocommerce/pull/61603
- 2026-03-24 (pull request, merged): "store operators can't reliably tell whether a customer is new or returning" The cost of delayed data. One box on the order page used the report tables, and staff acted on old numbers. On shops with the current order storage, that box now reads the live orders. The new query then added different currencies together, which a later pull request (69457, merged in October 2026) corrected. Even a small second query needs the same rules. https://github.com/woocommerce/woocommerce/pull/63715
- 2026-08-12 (pull request, merged): "disagreed on order counts and tax totals for the same tax code and period" One report used the date of creation and the others the date of payment. All of them now use the same configured date. https://github.com/woocommerce/woocommerce/pull/67553

## discourse/discourse
Discourse, a forum application. Its staff dashboard shows visits, sign-ups and activity. License: GPL-2.0.

**Limits of this example:** Only staff see these reports, so the number of viewers is small. A saved result can be up to an hour old. The daily totals use the database's day and not the reader's time zone. The update of totals does not remove a row for a country that no longer has visits on that day.

**Code and documents:**
- Report queries run read-only and stop after 20 seconds. Normal pages are not affected by this limit. https://github.com/discourse/discourse/blob/6693a3b5545d/app/models/report.rb#L267-L276
- The key of a saved report includes filters, dates and what the viewer may see. For results shared between administrators it also includes the language. https://github.com/discourse/discourse/blob/6693a3b5545d/app/models/report.rb#L214-L236
- A job calculates the usual reports every 30 minutes, but only if staff visited the site in the last week. https://github.com/discourse/discourse/blob/6693a3b5545d/app/jobs/scheduled/warm_dashboard_reports.rb#L4-L13
- The daily total is calculated again and replaced. It is not increased, so a second run does no harm. https://github.com/discourse/discourse/blob/6693a3b5545d/app/models/browser_pageview_country_daily_rollup.rb#L8-L30

**What the authors wrote** (the part after the quote is our reading):
- 2026-08-07 (commit): "so the first admin to land on" Before this change, the first visitor after the saved report expired had to wait for the full calculation. A background job now does it. https://github.com/discourse/discourse/commit/183ef04c1ddc
- 2026-05-26 (commit): "Storing them keeps the rollup reversible at the" Two reports moved to daily totals because they could time out on large sites. The author keeps rows that the report hides, and hides them when reading, so a later change of the rule does not damage old totals. https://github.com/discourse/discourse/commit/2cc3ac34e73b
- 2026-12-21 (pull request, merged): "Moderators cannot reuse admin results." Sharing saved results between administrators avoids the same query twice. The author limited it to six built-in reports where all administrators see the same data. https://github.com/discourse/discourse/pull/48206

## Lessons
- Begin with direct queries behind one function. Chatwoot could prepare another source without changing each report.
- A time limit only for reports is cheap and protects everyone else. Discourse has one and still added daily totals later for large sites.
- Agree on the meaning of each number before you make it faster. Chatwoot and WooCommerce both had reports that disagreed because of a rule, and not because of speed.
- Replace prepared totals, and do not add to them. Discourse and WooCommerce replace. Chatwoot adds and therefore needs a tool to rebuild a day.
- Fill and compare first, then switch. Show the time of the data from the first day.
- Do not use delayed tables where a person decides about one order or one customer.
- The customer filter is easy to forget in report code, because it is often written apart from the normal queries.

## What this does not show
No example here uses a read copy or a separate store for these reports, and none shows a limit of reports for each customer. That advice is ours, as is the separate group of connections. See read-replicas-without-stale-reads and move-app-data-to-a-warehouse for examples of the first two. The numbers for speed come from the authors, and we did not repeat them.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/reports-without-slowing-the-live-app/
