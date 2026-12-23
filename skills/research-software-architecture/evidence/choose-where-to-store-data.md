# Keep all data in one relational database, or move some of it to a different kind of store

Decide whether one relational database is enough, or some data needs a different kind of store.

## In short

**Usual way:** Most teams keep their main data in one relational database, usually PostgreSQL or MySQL, put uploaded files in object storage, and often add Redis for temporary data. We are sure that relational databases are the most used. That one of them is enough for an ordinary product is our judgement. You need more when a measured query, a table that grows without limit, or a search feature that the database lacks causes a real problem.

**Choices:**
- Keep everything in one relational database. Fits when: The data is related and changes together, and the database's own indexes and text search are fast enough on your real data.
- Keep the main data there, and add a store for one clear need. Fits when: One kind of data does not fit, such as events that are only added and counted, large files, or temporary data that you can create again.
- Make a column store the main home of one kind of data. Fits when: The product itself is reports over a very large number of events, and those events rarely change.

**Traps:**
- **Each fact has one store that is right when two disagree.** Users see two different numbers, and nobody can say which copy to repair.
- **A copy can be built again from the main store.** After a lost or damaged search index or report store, the data is gone for good, although it was "only a copy".
- **A deletion or a removed permission reaches every store in a known time.** Without reconciliation, deleted personal data stays in search results, reports and files.
- **Nothing important lives only in a store that may forget it.** A restart or full memory of the cache removes work that users thought was saved.

**Try first:** Stop it for ten minutes while users change data, then start it again. Expect: The main work continues. The missing changes arrive afterwards without manual repair.

**Sources:**
- Stack Overflow Developer Survey 2025, databases: "PostgreSQL 55.6% MySQL 40.5% SQLite 37.5% Microsoft SQL Server 30.1% Redis 28%" https://survey.stackoverflow.co/2025/technology
- Tailscale, a private network product, 2022: They kept their main data first in one JSON file, then in etcd, a key-value store that few teams use as a product database. It needed special code, above all for indexes, and only one person knew it well. They moved to SQLite, a common relational database, in one file with a continuous backup. https://tailscale.com/blog/database-for-2022
- zulip/zulip: Keeps its persistent data in PostgreSQL, and also uses it for full-text search over messages. https://github.com/zulip/zulip/blob/4351355c35c1/docs/overview/architecture-overview.md#L227-L230
- gitlabhq/gitlabhq: PostgreSQL is the default. Files, analytics and temporary data go to object storage, ClickHouse and Redis. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/doc/development/database/datastore_guidance.md#L9-L14
- PostHog/posthog: Keeps events in ClickHouse, a column store, and uses PostgreSQL beside it. https://github.com/PostHog/posthog/blob/91bf421c3992/docs/published/handbook/engineering/stack.md#L19-L20

## Choices
- **Keep everything in one relational database.** Fits when: The data is related and changes together, and the database's own indexes and text search are fast enough on your real data. Costs: Large reports, text search and normal requests share one server. Very large tables become slow to change and to clean.
- **Keep the main data there, and add a store for one clear need.** Fits when: One kind of data does not fit, such as events that are only added and counted, large files, or temporary data that you can create again. Costs: Another system to run, back up and watch. Data that is copied can be late or different, and each deletion must reach every copy.
- **Make a column store the main home of one kind of data.** Fits when: The product itself is reports over a very large number of events, and those events rarely change. Costs: Changing or deleting single rows is slow and complicated, and a transaction cannot cover both stores.

## What most teams do
Most teams keep their main data in one relational database, usually PostgreSQL or MySQL, put uploaded files in object storage, and often add Redis for temporary data. We are sure that relational databases are the most used. That one of them is enough for an ordinary product is our judgement. You need more when a measured query, a table that grows without limit, or a search feature that the database lacks causes a real problem.

**The examples below:** Zulip follows the usual way, with PostgreSQL for lasting data and small helper stores for the rest. GitLab is special because of its size, and PostHog because counting events is its product.
- Stack Overflow Developer Survey 2025, databases (survey): "PostgreSQL 55.6% MySQL 40.5% SQLite 37.5% Microsoft SQL Server 30.1% Redis 28%" In 2025 the four most used databases were relational, and Redis came next. People could choose several, so this does not show how many teams use only one. https://survey.stackoverflow.co/2025/technology
- Laravel documentation, Scout (search) (official docs): "For many applications, this is the simplest and most practical way to add search - no external service or additional infrastructure required." A widely used framework recommends search inside the existing relational database for many applications. https://laravel.com/docs/12.x/scout

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Tailscale, a private network product, 2022:** They kept their main data first in one JSON file, then in etcd, a key-value store that few teams use as a product database. It needed special code, above all for indexes, and only one person knew it well. They moved to SQLite, a common relational database, in one file with a continuous backup. "Every time someone else had to touch it, I had to explain it." **For you:** Count how many people on the team can work with a store. An unusual choice that one person understands becomes a limit before its speed does. https://tailscale.com/blog/database-for-2022
- **Fathom, a website analytics product with a very small team, 2021:** Reports for their largest customers were too slow in MySQL, even from summary tables. They nearly went live with Elasticsearch and stopped a few weeks before, because too much of the application depended on SQL. They moved the analytics data to a managed store for reports that speaks the MySQL language. "MySQL would take maybe 7 minutes to process a SUM/GROUP query for them, and our dashboard requests would just time-out" **For you:** A slow report on real data is a good reason to add a store. Before you choose it, list every email, export and test that must be rewritten. The article was written less than a month after the move, so it shows no long-term result. https://usefathom.com/blog/worlds-fastest-analytics
- **Zerodha, a stock broker in India, 2021:** For several years they ran one main PostgreSQL server and one copy, with 32 processor cores and 64 GB of memory each. Later they split the data over four servers and held close to 20 TB of trading history and reports. "It is telling of Postgres' resilience that the original setup stored and served billions of rows just fine." **For you:** Large tables alone are not a reason to leave a relational database. Zerodha writes most of its rows at night, so check that your own load is similar. https://zerodha.tech/blog/working-with-postgresql/

## Patterns in it
- [Polyglot Persistence](patterns/polyglot-persistence.md): The choice to use different kinds of stores for different kinds of data.
- [Search Index](patterns/search-index.md): Makes text search fast. It can be inside the relational database or in a separate search engine.
- [Change Data Capture (CDC)](patterns/change-data-capture.md): Copies changes from the main database to a second store, so the application does not have to write twice.
- [Cache-Aside](patterns/cache-aside.md): Keeps temporary copies in a fast store. Losing them must be harmless.
- [Read Replica](patterns/read-replica.md): A copy of the same database for reports and heavy reading. Try it before a different kind of store.
- [Outbox Pattern](patterns/outbox.md): Saves the order to change the second store in the same transaction as the change in the main database. PostHog does this for some deletions.
- [Reconciliation](patterns/reconciliation.md): Compares the second store with the main one and repairs what is missing or should be gone.

## Related pages
- [Keep a search index in step with the database without losing or reversing changes](keep-search-in-sync-with-the-database.md)
- [Choose how application data reaches a warehouse for reports](move-app-data-to-a-warehouse.md)
- [Cache expensive reads without leaving stale data behind after a write](cache-with-safe-invalidation.md)
- [Share one database, or let each part own its data](share-a-database-or-own-the-data.md)

## How it fits together
Our summary, not evidence.
1. Name the problem with a number, such as one slow query, the size of one table, or the cost of storage. Measure it on real data.
2. Try the simple steps first. These are an index, a better query, deleting or archiving old rows, splitting a large table by date, and a read-only copy for reports.
3. Describe the data. Ask how often a row changes, whether it needs a transaction with other data, how it is searched, how long it must live, and whether you can create it again.
4. Decide which store holds the truth for each kind of data. All others are copies that you can build again.
5. Choose how copies are updated. Do not write to two stores one after the other from the application and hope that both work. Save the change and the order to copy it in one transaction, or read the database's own list of changes.
6. Before real data goes in, solve backup and restore, access rights, separation of customers, and deletion of one person's data in the new store.
7. Fill the new store, compare it with the old one, send a small part of the reads there, and keep the old path until the results agree.
8. Write down every store that holds personal data. Check that each deletion reaches all of them.

## What must stay true
- **Each fact has one store that is right when two disagree.** Users see two different numbers, and nobody can say which copy to repair.
- **A copy can be built again from the main store.** After a lost or damaged search index or report store, the data is gone for good, although it was "only a copy".
- **A deletion or a removed permission reaches every store in a known time.** Without reconciliation, deleted personal data stays in search results, reports and files.
- **Nothing important lives only in a store that may forget it.** A restart or full memory of the cache removes work that users thought was saved.

## Tests worth having
- **Second store is down:** Stop it for ten minutes while users change data, then start it again. Expect: The main work continues. The missing changes arrive afterwards without manual repair.
- **Delete one person:** Delete a test person, then search for them in every store, including caches, files and tables added this year. Expect: Nothing is left after the promised time. If the check cannot finish, you are told.
- **Build the copy again:** Empty the second store in a test system and fill it from the main one. Expect: It works, and you know how long it takes.
- **Empty the cache:** Remove everything from the temporary store under normal load. Expect: The application gets slower for a while but loses nothing and stays up.

## zulip/zulip
Zulip, a team chat server written in Python and Django. License: Apache-2.0.

**Chose:** Keeps its persistent data in PostgreSQL, and also uses it for full-text search over messages.

**Limits of this example:** This is one main store, not one system. Zulip also runs memcached, Redis and RabbitMQ, and keeps uploaded files on disk or in a service like S3. Text search inside the same database still has a short delay, because the index column is filled in the background.

**Code and documents:**
- The rule for what belongs in the relational database. https://github.com/zulip/zulip/blob/4351355c35c1/docs/overview/architecture-overview.md#L227-L230
- Redis holds only short-lived data and does not save to disk. The text also explains why replacing one helper system with another would not improve Zulip. https://github.com/zulip/zulip/blob/4351355c35c1/docs/overview/architecture-overview.md#L172-L204
- Search uses a PostgreSQL feature. Its index is updated after delivery, so that sending stays fast. https://github.com/zulip/zulip/blob/4351355c35c1/docs/subsystems/full-text-search.md#L16-L27
- The search data is a column of the message table with its own index. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/models/messages.py#L180-L190

**What the authors wrote** (the part after the quote is our reading):
- 2016-08-27 (commit): "Because built-in PostgreSQL full text search doesn't support languages that don't put space between terms" The built-in search had a real gap. The project added an optional PostgreSQL extension instead of a separate search engine. The message does not compare the two. https://github.com/zulip/zulip/commit/683f49aa99ab
- 2019-03-18 (commit): "This is a common question we get in architecture discussions." The question was why Zulip does not replace memcached with Redis. The commit makes the answer in the documents clearer. https://github.com/zulip/zulip/commit/4f628fd94526
- 2020-05-14 (issue): "Zulip's full-text indexes can be partially corrupted when the database server's OS is upgraded." Search data can become wrong even inside one database. The repair proposed there is one SQL statement, which is possible because the messages and the search data are in the same table. The project then added a command that does this repair. https://github.com/zulip/zulip/issues/14982

## gitlabhq/gitlabhq
GitLab, a large platform for source code and CI. License: MIT, except for the parts marked otherwise.

**Chose:** PostgreSQL is the default. Files, analytics and temporary data go to object storage, ClickHouse and Redis.

**Limits of this example:** The linked guidance is advice for new data and does not prove that all existing data follows it. The same page names large tables whose big text values could live outside PostgreSQL. It also says not to use PostgreSQL for full-text search, but its table of stores does not name a search engine. The repository is a mirror, and the newer commits we checked for these pages give no reasons. The two history entries are from 2016 and 2019, before this guidance, and concern single features.

**Code and documents:**
- The reason for the guidance. Data that would fit better elsewhere adds to the fast growth of the main database. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/doc/development/database/datastore_guidance.md#L9-L14
- What each store is for, and what it is not for. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/doc/development/database/datastore_guidance.md#L21-L26
- Warning signs to look for in a planned table, such as text without a size limit or data that must be kept forever. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/doc/development/database/datastore_guidance.md#L56-L69
- ClickHouse is an addition for analytics, not a replacement for the main database. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/doc/integration/clickhouse.md#L25

**What the authors wrote** (the part after the quote is our reading):
- 2016-09-13 (commit): "This reduces the number of writes on the "projects" table." A counter of pushes moved from PostgreSQL to Redis. It changed often and only decides when to clean up a repository. The authors also name less vacuuming work in PostgreSQL as a gain. https://github.com/gitlabhq/gitlabhq/commit/4e87c0231324
- 2019-03-27 (commit): "Since external diffs are likely to be a bit slower than in-database ones" The text of code changes could already be stored outside the database. This commit adds a mode that moves only outdated ones, to balance speed and disk space. The authors expected a slower read and gave no measurement. https://github.com/gitlabhq/gitlabhq/commit/0e831b0b692f

## PostHog/posthog
PostHog, a product analytics platform. Its main job is to count and compare very large numbers of events. License: MIT, except for the ee directory.

**Chose:** Keeps events in ClickHouse, a column store, and uses PostgreSQL beside it.

**Limits of this example:** Reports over events are the product here, so this says little about an application that needs a few reports. The commit about speed says that a query was tested, but gives no numbers. We found no document that explains the first move to ClickHouse in 2020.

**Code and documents:**
- Both databases are part of the normal setup. https://github.com/PostHog/posthog/blob/91bf421c3992/docs/published/handbook/engineering/stack.md#L19-L20
- The ClickHouse events table. Each event also has a copy of the person's and groups' properties. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/models/event/sql.py#L111-L142
- A cost of two stores. A second row in PostgreSQL asks for the matching event in ClickHouse to be deleted. Saving it in the same transaction as the PostgreSQL deletion keeps the two together. https://github.com/PostHog/posthog/blob/91bf421c3992/docs/internal/clickhouse-deletion-coverage.md#L25-L26
- Another cost. The check that deleted rows are really gone cannot use an index and is too expensive to finish. https://github.com/PostHog/posthog/blob/91bf421c3992/docs/internal/clickhouse-deletion-coverage.md#L237-L240

**What the authors wrote** (the part after the quote is our reading):
- 2021-07-01 (commit): "For our largest teams this currently times out on postgres." A count over the properties of all people was too slow in PostgreSQL for the largest customers. This one query moved to ClickHouse after a test. https://github.com/PostHog/posthog/commit/06884e0e1ce0
- 2026-09-23 (pull request, merged): "a dictionary lookup is opaque to the primary key, so the count reads the whole table" Years later, deleting selected rows from the column store is still hard work. The project had made each run wait for proof that the rows were gone. That check could not finish, so for nine days no deletion request was marked as done. Now the check only reports, and a request can be marked as done without proof. https://github.com/PostHog/posthog/pull/105317
- 2026-11-18 (pull request, merged): "An erasure request completes and leaves AI observability prompts and completions in" A table that was added for one feature was missing from the deletion job. Personal data stayed there for up to about two months after the request was reported as complete. The fix was merged a week later. https://github.com/PostHog/posthog/pull/137642

## Lessons
- Start with the relational database and move data only for a reason that you can name. GitLab's list of warning signs is a useful test.
- Try the database's own features first. Zulip's search has stayed inside PostgreSQL, with an optional extension for more languages.
- Decide which store holds the real data. In Zulip and in GitLab's guidance, Redis holds only what may be lost.
- Before you choose a column store, ask how often single rows must change or be deleted. PostHog shows how much work this can be.
- Every new table or store with personal data must be added to the deletion job. PostHog missed one, and the job still reported success.

## What this does not show
None of the examples gives a size or a load at which one relational database stops being enough, and none compares cost or speed in numbers. We have no example of a project that moved data back. Do not claim that a second store will be faster without measuring this project's own queries. The flow, invariants and tests are our own summary.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/choose-where-to-store-data/
