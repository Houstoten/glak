# Test code that needs a database or an outside service

Test code that stores data or calls a service you do not control, such as a payment provider. The tests should find real mistakes, run at the same time without disturbing each other, give the same result every time, and not call the outside service on normal runs.

## In short

**Usual way:** The usual way is a separate test database, a rollback after each test, and a fake or mock for outside services. We are fairly sure of the database part, because Django does this by default. Some teams use SQLite in tests although production uses another database; it is easy to start with but hides differences. Recorded replies and checks against the live service are worth adding when a provider's changes have already broken you.

**Simpler option:** Start one real database of the same product and main version as production, in a container. Run the tests one after another, each inside a transaction that is rolled back. Put one small class around each outside service and replace it with a simple fake. Add parallel runs and recorded replies only when you need them.

**Too much when:** The code only calculates. Give it plain values and check the result. It needs no database and no replacement objects. You would only test that the database or a library does what its manual says.

**Traps:**
- **A test sees only its own data and the shared starting data.** Without a rollback or a separate database, one test finds rows from another. The result depends on the order and on how many workers run.
- **Database behaviour is tested on the engine that production uses.** Another engine may sort, compare text, lock and check constraints differently. The tests pass and the query fails in production.
- **Code that runs after a commit really runs in the test.** In a test that always rolls back, the commit never happens. The email or event is never sent, and a check that nothing wrong was sent passes for the wrong reason.
- **A fake refuses what the real service refuses, and something checks this.** Without a shared set of checks, the fake accepts a call that the provider rejects. Every test is green and the first customer gets the error.

**Try first:** Run the suite in random order, then with one worker and with many. Expect: The results are the same. No rows, databases or files are left behind.

**Sources:**
- Django documentation, testing tools: "it encloses the test code in a database transaction that is rolled back at the end of the test" https://docs.djangoproject.com/en/5.2/topics/testing/tools/
- Jimmy Bogard, .NET consultant and author of open-source libraries, about his teams' projects, 2020: His teams replaced the real database with one in memory to make tests faster. It ignored transactions and constraints and did not support the same queries. They still had to write the same tests for the real database, so they gave it up. He also says that putting a whole test in one transaction hid errors. https://www.jimmybogard.com/avoid-in-memory-databases-for-tests/
- zulip/zulip: Each parallel worker gets its own copy of a prepared database. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/lib/test_runner.py#L177-L192
- google/go-cloud: The in-memory storage runs the shared set of checks. https://github.com/google/go-cloud/blob/f7424cf9f735/blob/memblob/memblob_test.go#L132-L139
- mattermost/mattermost: Tests use a real PostgreSQL server with new databases. https://github.com/mattermost/mattermost/blob/2b8ad742a8e5/server/channels/store/storetest/settings.go#L130-L145

## Fits when
- A mistake could be in a query, a constraint, a transaction, or in how your code reads a reply from another service.
- Tests pass alone but fail together, on slow machines, or at the end of a month.
- Tests stay green while the real database or service refuses the same call.
- Old code opens its own connections and reads the clock directly, so nobody can test it.

## Too much when
- The code only calculates. Give it plain values and check the result. It needs no database and no replacement objects.
- You would only test that the database or a library does what its manual says.
- The service offers a reliable local version that starts in seconds. Use it before you build recording tools.

## Simpler option
Start one real database of the same product and main version as production, in a container. Run the tests one after another, each inside a transaction that is rolled back. Put one small class around each outside service and replace it with a simple fake. Add parallel runs and recorded replies only when you need them.

## What most teams do
The usual way is a separate test database, a rollback after each test, and a fake or mock for outside services. We are fairly sure of the database part, because Django does this by default. Some teams use SQLite in tests although production uses another database; it is easy to start with but hides differences. Recorded replies and checks against the live service are worth adding when a provider's changes have already broken you.

**The examples below:** Zulip follows the usual way for its database, but its large set of recorded Stripe replies is special. Go CDK is a library for many clouds, and Mattermost's emptying of tables with parallel databases fits a very large suite.
- Django documentation, testing tools (official docs): "it encloses the test code in a database transaction that is rolled back at the end of the test" The normal Django test class cleans up with a rollback. https://docs.djangoproject.com/en/5.2/topics/testing/tools/
- Microsoft, EF Core, choosing a testing strategy (official docs): "we recommend either writing your tests against your real database" Microsoft says that many users start with SQLite in tests and advises the real database instead. https://learn.microsoft.com/en-us/ef/core/testing/choosing-a-testing-strategy

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Jimmy Bogard, .NET consultant and author of open-source libraries, about his teams' projects, 2020:** His teams replaced the real database with one in memory to make tests faster. It ignored transactions and constraints and did not support the same queries. They still had to write the same tests for the real database, so they gave it up. He also says that putting a whole test in one transaction hid errors. "We've tried this (and other in-memory DBs, like SQLite), and it's always failed." **For you:** Start with the real database engine in tests. If each test runs in one transaction that is rolled back, use a fresh connection or session for each step, or some errors of your data library stay hidden. https://www.jimmybogard.com/avoid-in-memory-databases-for-tests/
- **Segment, a product for customer data that sends events to over 140 outside services, 2018:** Tests called the real partner services and failed because of expired logins or slow answers. They built a tool that records each request and answer once and plays it back later. The tests of all partners then ran in milliseconds, where one partner could take minutes before. "The outbound HTTP requests to destination endpoints during the test run was the primary cause of failing tests." **For you:** Recorded answers fit well when you talk to many outside services. The article does not say how they notice that a partner changed its answers, so add a scheduled run against the real services. https://segment.com/blog/goodbye-microservices/

## Patterns in it
- [Dependency Injection](patterns/dependency-injection.md): Passes the database connection, service client, clock and random source into the code, so that a test can supply its own.
- [Adapter](patterns/adapter.md): Keeps all calls to one outside service behind a small interface in your own terms. This is the place to swap in a fake and to run contract checks.
- [Consumer-Driven Contract Testing](patterns/consumer-driven-contract-testing.md) (optional): When another team in your company owns the service, checks your expectations against their code. It rarely works with a public provider.
- [Repository](patterns/repository.md) (optional): Collects the queries for one kind of data. Test it on the real database, and give the rest of the code plain data.
- [Unit of Work](patterns/unit-of-work.md) (optional): Gives one place that commits. Inner code that commits by itself breaks tests that rely on rollback.
- [Hexagonal Architecture](patterns/hexagonal-architecture.md): The small interface around one outside service on that page is a single port of this pattern. The page does not ask for the whole structure.
- [Containerization](patterns/containerization.md): Starts a real database of the same version as production for the tests.
- [Integration Testing](patterns/integration-testing.md): Explains the real database, separation of tests, and replacements for outside services.
- [Seeded Randomness](patterns/seeded-randomness.md): Supplies the random source that is passed into the code, and prints its seed when a test fails.

## Related pages
- [Choose a mix of unit, integration and end-to-end tests, and keep it stable and fast](choose-a-mix-of-tests.md)
- [Add tests to code that nobody understands before changing it](add-tests-to-code-nobody-understands.md)
- [Change a public API without breaking the programs that use it](change-a-public-api-without-breaking-clients.md)
- [Keep an outside API from leaking into the code](wrap-a-third-party-api.md)

## How it fits together
Our summary, not evidence.
1. Before you change old code, write a few tests at an outer edge you can already reach, such as an HTTP request and the stored rows. Keep them green while you restructure.
2. Move calculations and decisions into functions that receive plain values, including the current time. Pass in the database, clients, clock and random source.
3. Test queries, constraints and transactions on the same database engine as production, built by your real migrations. Let the test set-up refuse any database that is not marked as a test database, because it deletes data.
4. Give each parallel worker its own database, copied from a prepared template or taken from a pool. Do the same for files, cache keys and ports.
5. Undo each test's changes with a rollback. Use a separate, slower group with real commits for locks, races between connections, constraints that are checked only at commit, and work that starts after a commit. If you use an object-relational mapper, prepare, act and check with a fresh session each, because one session returns the object from its memory and hides that nothing was saved.
6. For an outside service, prefer a fake (a small working version, for example in memory) when many tests need its behaviour. Use a mock (an object with prepared answers that records calls) for one specific answer, such as a time-out or an error.
7. Use recorded replies when the real reply format matters. Remove secrets and personal data before you store them. Compare the request too, not only the order of calls.
8. Run the same checks against the fake and the real service. Run the real part on a schedule in a test account, outside the normal test run, and record again when you change the API version.
9. Freeze the clock where time matters. This does not change the database's own clock, so pass the time into queries that use now(). Print the random seed, or use fixed values. Block network access, so that a forgotten call fails at once.

## What must stay true
- **A test sees only its own data and the shared starting data.** Without a rollback or a separate database, one test finds rows from another. The result depends on the order and on how many workers run.
- **Database behaviour is tested on the engine that production uses.** Another engine may sort, compare text, lock and check constraints differently. The tests pass and the query fails in production.
- **Code that runs after a commit really runs in the test.** In a test that always rolls back, the commit never happens. The email or event is never sent, and a check that nothing wrong was sent passes for the wrong reason.
- **A fake refuses what the real service refuses, and something checks this.** Without a shared set of checks, the fake accepts a call that the provider rejects. Every test is green and the first customer gets the error.
- **Normal test runs do not need the outside service.** Without a fake or recording behind the adapter, a failure at the provider stops your work, and tests can create real charges or messages.
- **The same code gives the same result next month.** Without dependency-injection of the clock, or a tool that freezes it, a test fails on the last day of the month or when its sample data gets old.

## Tests worth having
- **Order and parallel runs:** Run the suite in random order, then with one worker and with many. Expect: The results are the same. No rows, databases or files are left behind.
- **Constraint and race:** On two real connections, commit the same unique value at the same time. Expect: One succeeds, and the code handles the refusal of the other. A test inside one rolled-back transaction cannot show this.
- **After-commit work:** Remove the code that sends the event after the commit. Expect: At least one test fails.
- **Changed request:** Change one field that you send to the service, and run against the recorded replies. Expect: The test fails because the request no longer matches. If it passes, your recordings check only how you read replies.
- **Fake and real service agree:** Run the shared checks on both, including a missing item, a duplicate, an invalid value and a repeated request. Expect: Both give the same results. Known differences are written down.
- **Another date:** Run the suite with the clock one year ahead, and across a month end and a daylight saving change. Expect: The same tests pass.

## zulip/zulip
Zulip, a team chat server written with Django and PostgreSQL. Its paid plans use the payment service Stripe. License: Apache-2.0.

**Limits of this example:** The Stripe replies are played back by test name, function and call number. The playback function does not look at the arguments, so a wrong request can go unnoticed until someone records again. Recording is started by hand, and we found no scheduled check against Stripe. The tidy-up code for recordings is long and specific to Stripe.

**Code and documents:**
- Each parallel worker gets its own copy of a prepared database. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/lib/test_runner.py#L177-L192
- Rollback separates tests in PostgreSQL. In Redis and memcached, each test uses its own random key prefix. https://github.com/zulip/zulip/blob/4351355c35c1/docs/testing/philosophy.md#L72-L82
- The limit of rollback. A second test class makes real commits, is used sparingly, and must clean up after itself. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/lib/test_classes.py#L2477-L2497
- Work planned for after the commit must be started on purpose in rolled-back tests. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/lib/test_classes.py#L2246-L2258
- The recorded reply is chosen by call number, not by the content of the request. https://github.com/zulip/zulip/blob/4351355c35c1/corporate/lib/test_stripe_class.py#L192-L211
- The rule against network calls, with reasons. https://github.com/zulip/zulip/blob/4351355c35c1/docs/testing/testing.md#L101-L118

**What the authors wrote** (the part after the quote is our reading):
- 2026-08-10 (commit): "The assertion would have passed no matter what the code under test did." A test checked that nobody was notified. The commit never happened in the test, so there was never anything to send. https://github.com/zulip/zulip/commit/710035fb12fb
- 2026-06-10 (pull request, merged): "no new fixtures are generated if there are no test changes" Recording again used to change many stored replies for no reason. The authors now replace changing values such as ids and dates, so that a difference means something. https://github.com/zulip/zulip/pull/39314
- 2026-10-02 (commit): "Several tests failed when the test database was built more than a few months before the tests ran" Prepared sample data gets old. Freezing the clock inside a test does not change the dates already in the database. https://github.com/zulip/zulip/commit/bd9482a02493
- 2023-10-01 (commit): "Letting the clock tick without a reason introduces the possibility of nondeterministic test failures" Setting the clock was not enough. The authors also stopped it from moving. https://github.com/zulip/zulip/commit/11390b70bec7

## google/go-cloud
Go CDK, a Go library that gives one interface to storage, messages and documents at several cloud providers. It includes in-memory versions. License: Apache-2.0.

**Limits of this example:** It is a library, not an application, and its purpose is to make providers interchangeable. An application needs a much smaller set of checks. Its automatic workflows run on pushes and pull requests with recorded replies. We found no scheduled run against the real services. Some checks are switched off because recordings are old or because providers differ.

**Code and documents:**
- The in-memory storage runs the shared set of checks. https://github.com/google/go-cloud/blob/f7424cf9f735/blob/memblob/memblob_test.go#L132-L139
- The Amazon S3 version runs the same checks, normally on recorded replies. https://github.com/google/go-cloud/blob/f7424cf9f735/blob/s3blob/s3blob_test.go#L131-L133
- Playback checks the request as well as the reading of the reply. A record mode makes live requests. https://github.com/google/go-cloud/blob/f7424cf9f735/internal/docs/design.md#L757-L774
- How recordings go stale. A newer check is skipped for S3 until someone with an account can record again. https://github.com/google/go-cloud/blob/f7424cf9f735/blob/s3blob/s3blob_test.go#L103-L104
- A structure that is easy to test. Shared logic is in one type, and the part to replace is a small interface. https://github.com/google/go-cloud/blob/f7424cf9f735/internal/docs/design.md#L76-L89

**What the authors wrote** (the part after the quote is our reading):
- 2026-12-21 (pull request, merged): "Real services keep their own copy, so code that works against them could behave differently in tests that use mempubsub." A fake with a large shared set of checks still differed from real services. The set had no check for this case, so the author added a new test. https://github.com/google/go-cloud/pull/3907
- 2026-06-12 (pull request, merged): "The subtest is commented out in drivertest.go for now since enabling it requires regenerating the record/replay files" The price of recordings. A new shared check needs access to every provider. A later commit on the same day switched it on with new recordings. https://github.com/google/go-cloud/pull/3727
- 2019-03-22 (pull request, merged): "The test in drivertest that verifies updates are atomic doesn't work for all providers." The promise was not the same everywhere, so the check moved to the in-memory version only. A fake can therefore promise more than a real service. https://github.com/google/go-cloud/pull/1639
- 2018-08-09 (issue, comment): "decided that this not feasible" The issue describes the same problem that Zulip had, large differences after each new recording. This project decided against cleaning the recordings. Its design document says that cleaning is fragile and makes them less faithful. https://github.com/google/go-cloud/issues/276#issuecomment-411900259

## mattermost/mattermost
Mattermost, a team chat server written in Go, with PostgreSQL. License: AGPL-3.0 or commercial for the server source, Apache-2.0 for some folders.

**Limits of this example:** It chose differently. The shared test helpers empty almost all tables before a database is used again, and we saw no rollback for each test in them. Parallel runs needed much work, because old tests shared settings of the whole process. Some application tests replace the storage layer with mocks, which do not check any query.

**Code and documents:**
- Tests use a real PostgreSQL server with new databases. https://github.com/mattermost/mattermost/blob/2b8ad742a8e5/server/channels/store/storetest/settings.go#L130-L145
- Parallel tests borrow a database from a pool and return it at the end. https://github.com/mattermost/mattermost/blob/2b8ad742a8e5/server/channels/store/sqlstore/testpool.go#L68-L99
- The borrowed database is cleaned before use, so rows from an earlier test are gone. Despite its name, the function empties the tables and does not drop them. https://github.com/mattermost/mattermost/blob/2b8ad742a8e5/server/channels/testlib/helper.go#L159-L181
- The mock choice. Even the start of the server needs prepared answers for storage calls. https://github.com/mattermost/mattermost/blob/2b8ad742a8e5/server/channels/app/helper_test.go#L271-L303

**What the authors wrote** (the part after the quote is our reading):
- 2025-05-30 (pull request, merged): "they have not been designed with concurrency in mind" Separate databases were not enough. The author lists global variables, environment variables, the current folder and a shared cache as causes of failures. https://github.com/mattermost/mattermost/pull/30078
- 2026-06-25 (pull request, merged): "sibling sqlstore tests can leave transient orphaned rows on the shared store pool database" A test counted all rows in the database and failed because of rows from others. The fix cleans first and checks only the test's own row. https://github.com/mattermost/mattermost/pull/36797
- 2026-09-19 (pull request, merged): "When both store calls land in the same millisecond, the assertion fails" Two actions in a row may get the same time. The author waited one millisecond, because a replaceable clock would have needed a change in the product code. https://github.com/mattermost/mattermost/pull/38657
- 2016-03-18 (commit): "Removed search test case where MySQL and PostgreSQL didn't agree" The product supported two engines then, and the same search test did not give the same result on both. https://github.com/mattermost/mattermost/commit/8326025d5bcb

## Lessons
- Use the real database engine. Mattermost had a search test on which two engines disagreed.
- Rollback is a good default for clean-up, but it hides after-commit work, locks and races. Keep a small group of tests with real commits, as Zulip does.
- Separate databases do not separate everything. Mattermost also had to handle global variables, environment variables, the current folder and the cache.
- Know what your recordings check. Go CDK compares the request. Zulip's playback only follows the order of calls.
- Plan who can record again. Without an account and a test environment, recordings stay old and new checks are skipped, as Go CDK shows for S3.
- A fake needs the same checks as the real service, and will still differ somewhere. Add a check for each difference you find.
- Treat time as an input. Zulip and Mattermost both had failures from a moving clock, old sample data, or two events in the same millisecond.

## What this does not show
No example measures how many bugs a real database finds compared with a fake. We found no example of a scheduled check against a live provider, so that step in the flow is our advice. Restructuring old code step by step is also our advice. The examples show only the resulting structure and its costs. We read the code and did not run the tests.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/test-code-that-needs-a-database-or-service/
