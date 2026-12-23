# Find out why a page or query is slow and cut database calls

Find which database work makes a page slow, fix that cause, and keep it from coming back. Changes on a live database do not block users.

## In short

**Usual way:** Most teams look at the queries that one slow page makes, load related rows together instead of one by one, and add a missing index. The documentation of large web frameworks teaches this order, so we are fairly sure of it. You need more, such as query statistics from production or tracing, when the page is fast on a test machine and slow only for some customers.

**Simpler option:** Turn on the query log for one slow request with realistic data. Count the queries and look for the same query repeated with different ids. Load those rows with one query, and add a test that fixes the number of queries. Often no index, cache or new tool is needed.

**Too much when:** Measurement shows that the time is spent outside the database, for example in an external call or in building the page. The table is small and will stay small. Reading all of it can be faster than using an index.

**Traps:**
- **The number of queries for a list does not depend on how many rows it shows.** Without request-batching, a page with 10 rows makes 11 queries and a page with 200 rows makes 201. It looks fast on a developer's computer and is slow for the largest customer.
- **Every index has a query that needs it.** Without a check of the existing indexes against composite-index, each fix adds another one. Every insert and many updates must then maintain them all, and they use disk space and memory.
- **Adding or removing an index does not stop writes on a busy table.** Without a concurrent build, a normal CREATE INDEX blocks writes until it is finished. On a large table, sign-ups or orders fail for that time.
- **Paging shows each row once while the data does not change.** Without a unique last sort column, as cursor-based-pagination also needs, rows with the same date can change places between two pages. A customer sees one order twice and another one never.

**Try first:** Request the page with 2 rows and with 50 rows, each with different related rows. Clear caches first and count the queries. Expect: Both requests make the same number of queries, below the written limit.

**Sources:**
- Django documentation, database access optimization: "This is a number one priority, after you have determined from profiling what indexes should be added." https://docs.djangoproject.com/en/5.2/topics/db/optimization/
- Dan Slimmon, an operations engineer at a company with one large Rails application, 2023: Their PostgreSQL server was the biggest available and ran at 60 to 80% load. Instead of splitting the database, two engineers spent about 3 months on finding and improving heavy queries, and two more moved some reading to a copy. The highest weekly load fell from 90% to 30%. https://blog.danslimmon.com/2023/08/11/squeeze-the-hell-out-of-the-system-you-have/
- zulip/zulip: Each request log line contains the database time and the number of queries. Slow requests also go to a separate log. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/middleware.py#L209-L236
- mastodon/mastodon: The index for the public timeline is built without blocking writes, outside a transaction. It contains only the rows that this query can return. A separate migration then removes the old index. https://github.com/mastodon/mastodon/blob/aa681189f3ef/db/post_migrate/20250129144440_add_new_public_index_to_statuses.rb#L3-L9
- pretix/pretix: The caller must ask for the cached value. By default the number is calculated again. https://github.com/pretix/pretix/blob/8dcb625506a1/src/pretix/base/services/quotas.py#L121-L156

## Fits when
- A page or endpoint is slow, or the database is busy, and nobody has measured where the time goes.
- A page makes more queries when it shows more rows.
- A query was fast with little data and is slow for your largest customers.

## Too much when
- Measurement shows that the time is spent outside the database, for example in an external call or in building the page.
- The table is small and will stay small. Reading all of it can be faster than using an index.
- The slow work is a rare report that nobody waits for. Run it in the background with a time limit.

## Simpler option
Turn on the query log for one slow request with realistic data. Count the queries and look for the same query repeated with different ids. Load those rows with one query, and add a test that fixes the number of queries. Often no index, cache or new tool is needed.

## What most teams do
Most teams look at the queries that one slow page makes, load related rows together instead of one by one, and add a missing index. The documentation of large web frameworks teaches this order, so we are fairly sure of it. You need more, such as query statistics from production or tracing, when the page is fast on a test machine and slow only for some customers.

**The examples below:** All three examples follow the usual way with ordinary Django or Rails tools. Their tests that limit the number of queries are more careful than what many teams have.
- Django documentation, database access optimization (official docs): "This is a number one priority, after you have determined from profiling what indexes should be added." The usual order is to measure first and then add the indexes that the measurement asks for. https://docs.djangoproject.com/en/5.2/topics/db/optimization/
- Django documentation, database access optimization, profiling (official docs): "As general programming practice, this goes without saying. Find out what queries you are doing and what they are costing you." Counting and measuring queries is treated as normal practice, not as an advanced step. https://docs.djangoproject.com/en/5.2/topics/db/optimization/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Dan Slimmon, an operations engineer at a company with one large Rails application, 2023:** Their PostgreSQL server was the biggest available and ran at 60 to 80% load. Instead of splitting the database, two engineers spent about 3 months on finding and improving heavy queries, and two more moved some reading to a copy. The highest weekly load fell from 90% to 30%. "There was no silver bullet." **For you:** Look for the queries that use most of the server before you plan a new architecture. Expect many small fixes, not one. https://blog.danslimmon.com/2023/08/11/squeeze-the-hell-out-of-the-system-you-have/
- **Mattermost, a team chat product, 2024:** A job that read 100 million posts in batches became slower with every batch. The index existed, but the condition with OR made the database read and throw away all earlier rows. A comparison of both columns together took 34 milliseconds instead of 24 seconds. The same change was about 50 times slower in MySQL, so they kept two versions. "Always, always, always assume PostgreSQL and MySQL will behave differently. Because they do." **For you:** Look in the plan for rows that are read and then thrown away. Test a new query on every database that you support. https://mattermost.com/blog/making-a-postgres-query-1000-times-faster/
- **Heap, a product analytics company with a very large PostgreSQL cluster, 2018:** They tested changes on a small copy of the data. Some changes then made single customers slower, and one stopped them from storing new data in time. They now send real reads and writes to a second server that has the change. "Unsurprisingly, this approach to benchmarking did not accurately map to production." **For you:** A test with little data can point the wrong way. A small team does not need a second live system, but should try the fix on a restored backup with the largest customer's data. https://www.heap.io/blog/testing-database-changes-right-way

## Patterns in it
- [Request Batching](patterns/request-batching.md): Loads related rows for a whole list in one or a few queries, instead of one query for each row.
- [Composite Index](patterns/composite-index.md): Gives an important query an index that matches its filter and its order. One index on several columns can often replace an index on only the first of them.
- [Distributed Tracing](patterns/distributed-tracing.md) (optional): Shows for real requests how much time went to each query, so you fix the part that costs most.
- [Cursor-Based Pagination](patterns/cursor-based-pagination.md) (optional): Continues a long list after the last row seen. Skipping thousands of rows (OFFSET) gets slower on every page.
- [Cache-Aside](patterns/cache-aside.md) (optional): Keeps a result that is expensive even with a good query, is read often, and may be a little old.
- [Materialized View](patterns/materialized-view.md) (optional): Stores the result of a heavy summary and refreshes it on a schedule, when a delay is acceptable.
- [Timeout](patterns/timeout.md) (optional): Stops one bad query from holding a connection and slowing everybody else.

## Related pages
- [Trace a request across services](trace-a-request-across-services.md)
- [Show reports and dashboards without slowing the live application](reports-without-slowing-the-live-app.md)
- [Control what each user can do with roles](role-based-permissions.md)
- [Choose ids for records](choose-record-ids.md)

## How it fits together
Our summary, not evidence.
1. Measure one slow request in production. Record total time, database time, number of queries and rows returned. Compare the slow customers with the normal ones.
2. Rank queries by total time, which is calls multiplied by average time. A 5 ms query that runs a million times can matter more than one slow report. In PostgreSQL the pg_stat_statements extension collects this.
3. If the number of queries grows with the number of rows, fix that first. Load the related rows together, and select only the columns you need.
4. For one slow query, read its plan on data of real size and shape. The plan is the list of steps the database chose. In PostgreSQL use EXPLAIN (ANALYZE, BUFFERS). ANALYZE really runs the statement, so test a write inside a transaction that you roll back.
5. Compare estimated rows with actual rows, and look at how often each step ran (loops). A large difference means wrong statistics or a condition the database cannot estimate. Try ANALYZE on the table or a clearer condition before a new index.
6. Before you add an index, check that no existing index already begins with the same columns, and that the query can use it. A function around the column, a leading wildcard or a different sort order can prevent that.
7. On a live PostgreSQL table, use CREATE INDEX CONCURRENTLY outside a transaction. It is slower and waits for old transactions. If it fails, it leaves an invalid index that still costs writes, so check for it, drop it, and try again. Give every other schema change a short lock_timeout and repeat it when it fails, because a waiting change makes all later queries on that table wait too.
8. Deploy, measure the same numbers again, and confirm that the new index is used. Remove the old index in a later step, also concurrently. First check that no replica uses it and that it does not enforce a unique rule.
9. Add a test with a query limit, and run it with a short and a longer list.
10. Consider a cache only now. Write down how old the value may be, what refreshes it, and what happens when it expires for many users at once.

## What must stay true
- **The number of queries for a list does not depend on how many rows it shows.** Without request-batching, a page with 10 rows makes 11 queries and a page with 200 rows makes 201. It looks fast on a developer's computer and is slow for the largest customer.
- **Every index has a query that needs it.** Without a check of the existing indexes against composite-index, each fix adds another one. Every insert and many updates must then maintain them all, and they use disk space and memory.
- **Adding or removing an index does not stop writes on a busy table.** Without a concurrent build, a normal CREATE INDEX blocks writes until it is finished. On a large table, sign-ups or orders fail for that time.
- **Paging shows each row once while the data does not change.** Without a unique last sort column, as cursor-based-pagination also needs, rows with the same date can change places between two pages. A customer sees one order twice and another one never.
- **A cached number is never the last check before a sale or a permission.** If cache-aside is used for the final decision, an old value can sell a ticket that is gone or let a removed user in.

## Tests worth having
- **Longer list:** Request the page with 2 rows and with 50 rows, each with different related rows. Clear caches first and count the queries. Expect: Both requests make the same number of queries, below the written limit.
- **Realistic data:** Run the important queries on a copy with production-like size, including the largest customer. Remove or mask personal data first. Expect: The time is within the target, and the plan does not read far more rows than it returns.
- **Writes during the index build:** Build the index on a large copy while a script keeps inserting and updating rows. Expect: Writes continue. The index is valid at the end.
- **Failed index build:** Cancel the build halfway, then run the migration again. Expect: The migration finds and removes the invalid index, or stops with a clear message. It does not report success because the name exists.
- **Equal sort values:** Give 100 rows the same date and read all pages. Expect: Every row appears exactly once.
- **Cache expires under load:** Send 200 parallel requests at the moment the cached value expires. Expect: The database does not get 200 copies of the expensive query, and nothing waits for a long time on a lock.

## zulip/zulip
Zulip, a team chat server written in Python and Django on PostgreSQL. License: Apache-2.0.

**Limits of this example:** Index changes are concurrent only when a setting is on. It is on for the hosted service and off by default, because the normal upgrade stops the server first. The tests fix an exact number of queries, so improvements also require a test change. The numbers in the commits come from the authors. We read the code and did not run it.

**Code and documents:**
- Each request log line contains the database time and the number of queries. Slow requests also go to a separate log. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/middleware.py#L209-L236
- A warning about measurement. Turning many rows into objects takes time that is not counted as database time. https://github.com/zulip/zulip/blob/4351355c35c1/docs/subsystems/logging.md#L128-L133
- A test helper that counts queries. When the count changes, it prints every query and asks for an explanation in the pull request. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/lib/test_classes.py#L1472-L1500
- The rule for indexes on large tables, for adding and for dropping. An index on an expression also needs ANALYZE afterwards. https://github.com/zulip/zulip/blob/4351355c35c1/docs/subsystems/schema-migrations.md#L212-L247

**What the authors wrote** (the part after the quote is our reading):
- 2026-06-27 (commit): "This is inefficient query and times out in server with high traffic." The database started from all recent messages on the server. A limit on another column let it start from one user's messages, through an index that already existed. The author tested with about 5.5 million rows and put the plan in the commit. https://github.com/zulip/zulip/commit/037efd79c5ae
- 2024-03-11 (commit): "can be wildly off, due to poor statistics generation" A wrong estimate made the database read a whole index. Smaller batches of 50 instead of 100 were enough to get a good plan. A plan can change with the size of the input. https://github.com/zulip/zulip/commit/6e91e326e9fb
- 2023-07-11 (commit): "more efficent to hit the database than memcached" The author measured a cache and removed it for this lookup. For about 30 rows or more, one simple indexed query was faster than the cache. The numbers come from the author's own server. https://github.com/zulip/zulip/commit/046e4c715b49
- 2026-10-11 (commit): "The setting is off in development and CI, so nothing caught that mistake before deployment." A concurrent index inside a transaction failed only in production, where the setting was on. A code check now looks for this mistake. https://github.com/zulip/zulip/commit/65e8549b882c

## mastodon/mastodon
Mastodon, a social network server written in Ruby on Rails on PostgreSQL. License: AGPL-3.0-only.

**Limits of this example:** The query plans in the 2020 change show estimates, not measured times. The author reports that processor use of the database fell at once, for one server. Its test helper counts queries but is used in only some tests. We found no general limit for every page.

**Code and documents:**
- The index for the public timeline is built without blocking writes, outside a transaction. It contains only the rows that this query can return. A separate migration then removes the old index. https://github.com/mastodon/mastodon/blob/aa681189f3ef/db/post_migrate/20250129144440_add_new_public_index_to_statuses.rb#L3-L9
- What a failed concurrent build needs. Duplicates are merged and the index is built again. For other errors the unfinished index is removed. https://github.com/mastodon/mastodon/blob/aa681189f3ef/db/post_migrate/20260720104058_add_unique_index_on_accounts_uri.rb#L47-L68
- A mixed list of notifications loads its related posts once for each type, not once for each row. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/models/notification.rb#L193-L205
- A small test helper that counts the queries of a block of code. https://github.com/mastodon/mastodon/blob/aa681189f3ef/spec/support/matchers/sql_queries.rb#L8-L24

**What the authors wrote** (the part after the quote is our reading):
- 2020-01-21 (pull request, merged): "We created the index at 17:00 and CPU usage decreased immediately." The slow timeline was found after an upgrade. The author compared the plan before and after on their own server's data, and checked the effect in production. https://github.com/mastodon/mastodon/pull/12886
- 2023-12-13 (pull request, merged): "associations were actually not getting preloaded as expected" Code that looked like loading related rows together did nothing, because one call was missing. The author did not know for how long. A query count in a test can find this, reading the code did not. https://github.com/mastodon/mastodon/pull/28339
- 2024-10-23 (pull request, merged): "we don't need to also maintain a single column index for them" Four indexes repeated the first column of a longer index, so they were removed. https://github.com/mastodon/mastodon/pull/32454
- 2026-08-03 (pull request, merged): "This was erroneously removed in" Another index was lost by accident in a large change and was put back three days later. Compare the list of indexes in the schema before and after each change. https://github.com/mastodon/mastodon/pull/40029

## pretix/pretix
pretix, a ticket shop written in Python and Django. License: AGPL-3.0 with additional terms.

**Limits of this example:** This project chose a cache where Zulip removed one. Counting free tickets needs several sums, and many visitors ask for the same answer. The cached value may be two minutes old. The code still allows many recalculations when the value expires, and limits only the repeated writes to the cache.

**Code and documents:**
- The caller must ask for the cached value. By default the number is calculated again. https://github.com/pretix/pretix/blob/8dcb625506a1/src/pretix/base/services/quotas.py#L121-L156
- The comment describes what happens when a popular value expires, and why only one request in ten seconds writes it. https://github.com/pretix/pretix/blob/8dcb625506a1/src/pretix/base/services/quotas.py#L187-L196
- The page list for very large tables does not count all rows. If the page is full, it offers a next page, which may be empty. https://github.com/pretix/pretix/blob/8dcb625506a1/src/pretix/control/views/__init__.py#L114-L118
- A test with an upper limit instead of an exact number, for the request that checks in a ticket. https://github.com/pretix/pretix/blob/8dcb625506a1/src/tests/api/test_checkin.py#L686-L693

**What the authors wrote** (the part after the quote is our reading):
- 2024-11-06 (pull request, merged): "PostgreSQL executes the subquery with the window function 14082 times" A filter for about 14,000 tickets took 7 minutes. The plan showed one step repeated for every ticket. Removing an unnecessary level of the query fixed it, without an index or a cache. https://github.com/pretix/pretix/pull/4607
- 2023-02-24 (pull request, merged): "pagination might lead to inconsistent results being returned" Sorting by a date that is not unique could show wrong pages. The author added the id as the last sort column, and measured one query that became about 200 times slower, because no index matched the new order. The code now has an index on both columns. https://github.com/pretix/pretix/pull/3061
- 2021-03-29 (pull request, merged): "this caused very long lock times on the database which brought the whole system down" The first cache was stored in the main database. When it expired, hundreds of requests updated the same rows and waited for each other. The cache moved to Redis. Adding a cache had created a new failure. https://github.com/pretix/pretix/pull/2010

## Lessons
- Read the plan before you add an index. The two slow Zulip queries and the 7-minute pretix query were fixed by changing the query or the number of ids in it. Mastodon's timeline needed a new index.
- Test with the largest customer's data. pretix was slow at 14,000 tickets, and Zulip's author built millions of rows to test the fix.
- Count queries in tests. Zulip and Mastodon show that code which looks right can still make too many calls.
- Remove indexes that repeat another one, but check each case. Mastodon removed several correctly and lost one by accident.
- A cache is the wrong fix for repeated queries, a missing index or a value that must be exact. Zulip measured one that was slower than the database, and pretix had one that stopped the system.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/find-and-fix-slow-queries/
