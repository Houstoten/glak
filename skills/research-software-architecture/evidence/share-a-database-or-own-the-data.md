# Share one database, or let each part own its data

Decide whether modules or services use the same tables, and how to separate the data when sharing hurts.

## In short

**Usual way:** Our judgement is that most ordinary teams run one application with one main database, often with a read copy later. Common frameworks start this way, and Microsoft's architecture guide calls it the traditional approach used in many applications. An own database for each service is the usual advice once services are released by separate teams. We found no survey that counts this. The sign that you need more is a table change that needs a meeting, or one heavy query that slows down everybody.

**Choices:**
- One database, and every table has one owner. Fits when: One application or a few services, released by one or two teams. This is the usual start. Other parts ask the owner through its code or API.
- One database server, with a separate schema and login for each part. Fits when: Teams get in each other's way, but you still want one backup and one server. A schema is a named group of tables. The logins make the database enforce the rule.
- A separate database for each part. Fits when: A part must survive the failure or load of another, needs another kind of storage, or belongs to a team that releases by itself.
- A read copy for the part that only needs to look. Fits when: Another part, or a report, reads often and can accept data that is seconds or minutes old. It combines with each choice above.

**Traps:**
- **Each piece of data has one part that may change it.** Without modular-monolith or database-per-service rules, the shop and the support tool both set an order's state, and refunds are sent for orders that are still open.
- **A copy says how old it is and can be rebuilt from the owner.** Without a version and a rebuild for the materialized-view, one lost message leaves a wrong price in the copy for ever.
- **A change that matters to another part reaches it, also after a crash.** Without outbox, the order is saved, the process stops, and the stock service never hears about it.
- **The failure of one part's database stays in that part.** Without circuit-breaker or short timeouts, all web processes wait for one dead database, and the whole application stops.

**Try first:** Try to read and write another part's table with each login. Expect: The database refuses. With one shared login, an automatic check of the code fails instead.

**Sources:**
- Django documentation, multiple databases: "Most of the rest of Django’s documentation assumes you are interacting with a single database." https://docs.djangoproject.com/en/6.0/topics/db/multi-db/
- Stitch Fix, an online clothing company, then growing fast, 2016: Most applications read and wrote one database. With more teams it became a single point of failure and slowed changes. They describe the plan: put one interface in front of a table, move all callers to it, make it a service, and move the table last. The author adds that services at eBay failed because they still shared databases. https://multithreaded.stitchfix.com/blog/2016/05/03/un-sharing-the-database/
- openedx/openedx-platform: The usual way. Both programs use one main database by default. Parts should talk through code interfaces, and some keep read copies of course data. https://github.com/openedx/openedx-platform/blob/95de31d23835/openedx/envs/common.py#L400-L414
- PostHog/posthog: One main database for most of the application, and an own database for new products. https://github.com/PostHog/posthog/blob/91bf421c3992/products/README.md#L243-L247
- backstage/backstage: Each plugin gets its own database by default, usually on one server. With PostgreSQL, a setting changes this to one schema for each plugin. https://github.com/backstage/backstage/blob/c0844327254f/docs/overview/architecture-overview.md#L114

## Choices
- **One database, and every table has one owner.** Fits when: One application or a few services, released by one or two teams. This is the usual start. Other parts ask the owner through its code or API. Costs: The rule must be checked by review or tools, because the database allows every query. All parts share the same limits, locks and failures.
- **One database server, with a separate schema and login for each part.** Fits when: Teams get in each other's way, but you still want one backup and one server. A schema is a named group of tables. The logins make the database enforce the rule. Costs: Heavy queries and outages still hit everybody. Joins between schemas remain possible if someone grants the right.
- **A separate database for each part.** Fits when: A part must survive the failure or load of another, needs another kind of storage, or belongs to a team that releases by itself. Costs: No joins, foreign keys or shared transactions between the parts. More backups, connections, upgrades and alerts. Data can disagree for a while.
- **A read copy for the part that only needs to look.** Fits when: Another part, or a report, reads often and can accept data that is seconds or minutes old. It combines with each choice above. Costs: The copy can be late or wrong, so it needs a version, a way to rebuild it, and rules for deleting personal data.
- **Several services write to the same tables.** Fits when: Only as a short step while you split something, with a date for the end. Costs: Nobody can change a table alone, and rules in one service are skipped by another. No example on this page recommends it.

## What most teams do
Our judgement is that most ordinary teams run one application with one main database, often with a read copy later. Common frameworks start this way, and Microsoft's architecture guide calls it the traditional approach used in many applications. An own database for each service is the usual advice once services are released by separate teams. We found no survey that counts this. The sign that you need more is a table change that needs a meeting, or one heavy query that slows down everybody.

**The examples below:** Open edX follows the usual way, although it is large. PostHog keeps the usual way for most parts and adds databases for new products after outages. Backstage is special, because it is a framework for plugins by many authors.
- Django documentation, multiple databases (official docs): "Most of the rest of Django’s documentation assumes you are interacting with a single database." One database is the normal case in a widely used framework. The page also says that relations over several databases are not supported. https://docs.djangoproject.com/en/6.0/topics/db/multi-db/
- Microsoft, .NET microservices guide, data sovereignty per microservice (guide): "the traditional (monolithic data) approach used in many applications is to have a single centralized database or just a few databases" One central database is common, and the guide recommends own data for each service only for the microservices style. https://learn.microsoft.com/en-us/dotnet/architecture/microservices/architect-microservice-container-applications/data-sovereignty-per-microservice
- AWS Prescriptive Guidance, shared-database-per-service pattern (guide): "You need to carefully assess the application architecture before adopting this pattern" A large cloud provider lists the shared database as a possible pattern for services, and warns about tables that several services write to. https://docs.aws.amazon.com/prescriptive-guidance/latest/modernization-data-persistence/shared-database.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Stitch Fix, an online clothing company, then growing fast, 2016:** Most applications read and wrote one database. With more teams it became a single point of failure and slowed changes. They describe the plan: put one interface in front of a table, move all callers to it, make it a service, and move the table last. The author adds that services at eBay failed because they still shared databases. "For an early- and mid-stage startup, a monolithic database is absolutely the appropriate architecture choice." **For you:** Share while you are small, and move the table as the last step, not the first. The text was written during the work, so it does not show the end. https://multithreaded.stitchfix.com/blog/2016/05/03/un-sharing-the-database/
- **Datadog, a large monitoring company, 2025:** Many teams used the same tables, and nobody knew who depended on them. They first gave each area its own schema and login, then took rights away step by step, and only then moved data. When they wrote this, two workloads had gone all the way. "Breaking apart a shared database is far from an obvious win—it’s expensive, time-consuming, and not always the right answer." **For you:** Own schemas and logins give much of the gain, and a removed right is easy to give back. Without a team that runs databases, stop there unless one part hurts the others. The author sells something here: Datadog sells the monitoring that the article uses to follow the move. https://www.datadoghq.com/blog/engineering/unwinding-shared-database/
- **GitHub, a code hosting company, 2021:** GitHub kept one application and moved groups of tables out of its main database. A file lists the owner group of each table, and automatic checks find queries and transactions that cross groups. The load on the hosts of the old main database's data fell by 50% by 2021. "Before database tables can be moved physically, we have to make sure they are separated virtually in the application layer" **For you:** You can separate data without separate services. The list of owners and a check in the tests are cheap and work in a small application too. https://github.blog/engineering/infrastructure/partitioning-githubs-relational-databases-scale/

## Patterns in it
- [Shared Database](patterns/shared-database.md): Describes what several programs gain and risk when they use the same tables.
- [Least Privilege](patterns/least-privilege.md): Gives each part a login that can reach only its own tables.
- [Data Contract](patterns/data-contract.md): Says which columns other parts and reports may rely on, and what happens before they change.
- [Modular Monolith](patterns/modular-monolith.md): Keeps one application and one database, with clear parts inside. It gives most of the order without the costs of separate databases.
- [Bounded Context](patterns/bounded-context.md): Helps to find which part owns which data, by looking at who sets the rules for it.
- [Database per Service](patterns/database-per-service.md): Describes the full separation, in which only the owner can reach its data.
- [Architecture Fitness Function](patterns/architecture-fitness-function.md): An automatic check that fails when one part uses the tables of another.
- [Outbox Pattern](patterns/outbox.md): Saves the message about a change together with the change, so that the copies of other parts are not missed.
- [Change Data Capture (CDC)](patterns/change-data-capture.md): Feeds copies and reports from the database's own log of changes. It ties the reader to the table layout unless you publish a separate form.
- [Materialized View](patterns/materialized-view.md): Holds a ready-made copy for reading, shaped for the part that reads.
- [Saga](patterns/saga.md): Replaces a transaction over two databases with steps that can be undone.
- [Expand-Contract Migration](patterns/expand-contract-migration.md): Moves tables while old and new code run together.
- [Circuit Breaker](patterns/circuit-breaker.md): Stops waiting for a database that is down, so that its failure stays in one part.

## Related pages
- [Split a service into several, or keep one with clear parts](split-or-keep-one-service.md)
- [Show who changed what, and undo it](show-who-changed-what-and-undo-it.md)
- [Keep a copy of your data in another team's or company's system up to date](keep-a-copy-in-another-system-up-to-date.md)
- [Merge duplicated code or leave the copies](merge-or-keep-duplicated-code.md)

## How it fits together
Our summary, not evidence.
1. Write a list of tables with one owner each. Then list who else reads or writes them. Database logs of queries by login show uses that nobody remembers, also scripts, reports and people with a query tool.
2. Name the pain. Unclear rules need an owner and an interface. Locks, load and failures need separate databases. Slow reports need a copy. Do not split a database to repair unclear code.
3. Remove foreign writes first. Every change to a table goes through its owner. Then replace foreign reads with calls to the owner, or with a copy.
4. Give each part its own login with rights only on its own tables. First log which login uses which table for long enough to see monthly jobs, then take the other rights away.
5. Look at each join, foreign key and transaction that crosses the line. A join becomes a call for many ids at once, or a copy. A foreign key becomes a plain id with a check for lost rows. A transaction becomes steps with a stored message, or the two parts belong together after all.
6. Move the tables to an own schema first. This shows forgotten uses and is easy to undo.
7. Only if needed, move to an own database. Copy the data, keep the copy up to date, compare both, switch reads, then switch writes at one moment. Never let the application write to both without a way to find differences. Keep a tested way back, and plan for writes that arrived after the switch.
8. Set short connection timeouts for the new database, and decide what each page shows when it is down.
9. For reports over all parts, load the data into one separate store. Do not give the report tool rights on every database. Agree on which columns are published and who is told before they change. See move-app-data-to-a-warehouse.
10. Write down how a person is deleted in every database and copy, and how you restore several databases to matching times.

## What must stay true
- **Each piece of data has one part that may change it.** Without modular-monolith or database-per-service rules, the shop and the support tool both set an order's state, and refunds are sent for orders that are still open.
- **A copy says how old it is and can be rebuilt from the owner.** Without a version and a rebuild for the materialized-view, one lost message leaves a wrong price in the copy for ever.
- **A change that matters to another part reaches it, also after a crash.** Without outbox, the order is saved, the process stops, and the stock service never hears about it.
- **The failure of one part's database stays in that part.** Without circuit-breaker or short timeouts, all web processes wait for one dead database, and the whole application stops.

## Tests worth having
- **Foreign query:** Try to read and write another part's table with each login. Expect: The database refuses. With one shared login, an automatic check of the code fails instead.
- **One database down:** Make one database unreachable by dropping its network traffic, not only by stopping it. Expect: Only pages of that part fail, and they fail within your time limit.
- **Lost and repeated messages:** Drop one update for a copy, send another twice, and send two in the wrong order. Expect: The copy ends with the owner's value, or a comparison job reports the difference.
- **Rebuild the copy:** Delete the read copy and build it again while users work. Expect: You know how long it takes, and readers see old data or a clear message, not half of it.
- **Change a table:** Rename a column in one part and release only that part. Expect: Other parts and the reports go on working.
- **Restore:** Restore one database to one hour ago while the others stay as they are. Expect: You can find and repair ids that now point to nothing.

## openedx/openedx-platform
Open edX, a large Django application for online courses. Its two main programs are the LMS for learners and Studio for authors. License: AGPL-3.0-only.

**Chose:** The usual way. Both programs use one main database by default. Parts should talk through code interfaces, and some keep read copies of course data.

**Limits of this example:** The rules are written agreements. The database does not enforce them, and the decision records say that parts had already mixed. The full course content is in a separate MongoDB store that both programs read. A few tables, such as the history of learners' answers, are placed in a second database.

**Code and documents:**
- The shared settings give both programs the same default database. https://github.com/openedx/openedx-platform/blob/95de31d23835/openedx/envs/common.py#L400-L414
- The rule. Each part offers functions in one file and does not hand out its tables. https://github.com/openedx/openedx-platform/blob/95de31d23835/docs/decisions/0002-inter-app-apis.rst#L24-L31
- Why a part should copy course data at the time of publishing. If the source has a fault, learners see old data instead of an error. https://github.com/openedx/openedx-platform/blob/95de31d23835/docs/decisions/0011-limit-modulestore-use-in-lms.rst#L32-L35
- The copy is refreshed by a background task. The comment warns that a task can start before the change is saved and then read old data. https://github.com/openedx/openedx-platform/blob/95de31d23835/cms/djangoapps/contentstore/signals/handlers.py#L137-L154

**What the authors wrote** (the part after the quote is our reading):
- 2021-05-13 (commit): "Explains why we want to limit Modulestore access" The decision to stop reading the shared course store in new learner features and to use smaller copies. The modulestore is the store for full course content. https://github.com/openedx/openedx-platform/commit/da2bae21aefd
- 2021-01-22 (pull request, merged): "This makes learning_sequences unaware of modulestore" The owner of the course data now pushes a copy at each publish. Before, the reading part fetched it with a command. The authors say that this makes the part easier to take out later. https://github.com/openedx/openedx-platform/pull/26145

## PostHog/posthog
PostHog, a product analytics application in Django with many products inside. License: MIT, except for the ee directory.

**Chose:** One main database for most of the application, and an own database for new products.

**Limits of this example:** Only four products have a route to an own database in the version we read. The reason was failures that spread, and the own database alone did not solve that. The authors also needed short timeouts and a circuit breaker. Foreign keys and shared transactions to the main database are gone.

**Code and documents:**
- Products use each other through interfaces, and the separate database enforces it. The text also says when a product may stay in the main database. https://github.com/PostHog/posthog/blob/91bf421c3992/products/README.md#L243-L247
- The price. No joined loading, no automatic deletion and no transaction over both databases. https://github.com/PostHog/posthog/blob/91bf421c3992/products/README.md#L301-L305
- The list of products with an own database. https://github.com/PostHog/posthog/blob/91bf421c3992/products/db_routing.yaml#L1-L9
- The code refuses relations between rows in different databases. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/product_db_router.py#L42-L48

**What the authors wrote** (the part after the quote is our reading):
- 2026-03-17 (pull request, merged): "database problem cascades into an app-wide outage because Django workers are a shared pool with no isolation" The reason, after two incidents. This first version was taken back on the day it was merged. https://github.com/PostHog/posthog/pull/51267
- 2026-03-23 (pull request, merged): "because migrations failed through PgBouncer" The second attempt, three days later. PgBouncer shares database connections between processes. Changes to tables now use a direct connection. Each new database needs its own working path for such changes. https://github.com/PostHog/posthog/pull/51896
- 2026-06-09 (pull request, merged): "But separate databases alone don't prevent the failure mode that motivated the project" Processes still waited for an unreachable database until none were free. The circuit breaker makes these calls fail at once. https://github.com/PostHog/posthog/pull/62443
- 2026-08-27 (pull request, merged): "A product-database migration that loses a lock race blocks the deploy until someone intervenes by hand." The care that the main database already had, with repeats and time limits, was missing for the new ones and had to be added. https://github.com/PostHog/posthog/pull/90213

## backstage/backstage
Backstage, a framework for internal developer portals in TypeScript. Its backend is made of plugins, often written by different teams. License: Apache-2.0.

**Chose:** Each plugin gets its own database by default, usually on one server. With PostgreSQL, a setting changes this to one schema for each plugin.

**Limits of this example:** This fits a framework, whose plugins come from many authors. It is not a typical application. The separation is by name. Unless the operator sets separate logins, all plugins use the same one, so by our reading nothing stops a plugin on purpose from opening another database.

**Code and documents:**
- The authors' reason for one database for each plugin. https://github.com/backstage/backstage/blob/c0844327254f/docs/overview/architecture-overview.md#L114
- The two ways to divide. The default is a database for each plugin. https://github.com/backstage/backstage/blob/c0844327254f/packages/backend-defaults/config.d.ts#L779-L791
- Each plugin that opens its database gets its own group of connections, so the number of connections grows with the number of plugins. https://github.com/backstage/backstage/blob/c0844327254f/docs/backend-system/core-services/database.md#L49-L57

**What the authors wrote** (the part after the quote is our reading):
- 2020-10-14 (issue, comment): "All databases are plugin databases, since the backend doesn't have its own database." A maintainer describes the rule. The backend itself keeps no data in a shared database. https://github.com/backstage/backstage/issues/2894#issuecomment-708404400
- 2021-10-28 (pull request, merged): "client plugins to work in separate schemas in the same db" Schemas in one database were added later as a second way. https://github.com/backstage/backstage/pull/7822
- 2026-10-26 (issue): "This breaks the per-plugin credentials pattern" A user reports that separate logins for each plugin stopped working after an internal change. The issue was open when we read it. In some setups the start fails, in another the plugin's own role is silently ignored. So test the separation itself. https://github.com/backstage/backstage/issues/36478

## Lessons
- An owner for each table is the main step, and it needs no new database. Open edX works on this inside one database.
- Know which problem a separate database solves. PostHog wanted to contain failures, and also needed timeouts and a circuit breaker for that.
- Each new database needs its own care for table changes, connections and alerts. PostHog met this in the first deploy and again months later.
- A read copy turns a failure of the owner into old data. Refresh it after the change is saved, not before.
- Schemas are a useful middle step. Backstage offers both ways with one setting.

## What this does not show
No example shows a complete split of an old shared database into several, with numbers before and after. None gives a measured gain in speed or team time. Reports over all databases are not shown. The steps for separating, the flow, invariants, tests and the choice of separate schemas with separate logins are our own advice. We read the code and did not run it. Whether to have several services at all is discussed in split-or-keep-one-service, and automatic checks of borders in limit-what-parts-may-import.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/share-a-database-or-own-the-data/
