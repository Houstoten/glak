# Integration Testing

Test several real parts of an application together, such as an HTTP handler, its logic and its database, to find mistakes in how they are connected.

Also called: Integration Tests, API Tests, Database Tests, Service Tests, Testcontainers, Component Integration Tests

## Seen in these pages
- [Choose a mix of unit, integration and end-to-end tests, and keep it stable and fast](../choose-a-mix-of-tests.md): The choice "mostly integration tests through the public API", with Zulip as the example.
- [Choose how to organise the code of a game](../structure-a-game.md): Runs real rules for many steps without a window, and compares the result.
- [Test code that needs a database or an outside service](../test-code-that-needs-a-database-or-service.md): Explains the real database, separation of tests, and replacements for outside services.

## In a real project: zulip/zulip
Zulip, a team chat server written with Django and PostgreSQL.

- What it does: Most server tests send a complete HTTP request to the API and check both the answer and the stored state. The API is stable for its clients, so the tests rarely change when internal code does.
- Limits: This works because the suite is fast, with a goal of about one minute for the backend. The time is the project's own goal, and we did not measure it.
- The choice, and the investment in speed that makes it possible. https://github.com/zulip/zulip/blob/4351355c35c1/docs/testing/philosophy.md#L158-L172
- Each test is undone at the end, each process has its own database, and outside HTTP services are replaced. https://github.com/zulip/zulip/blob/4351355c35c1/docs/testing/philosophy.md#L69-L80
- 2026-08-10 (commit): "The assertion would have passed no matter what the code under test did." The limit of undoing each test. Work planned for after the commit never ran, so a test that expected no message could not fail. https://github.com/zulip/zulip/commit/710035fb12fb

## Problem
Unit tests replace the database and other parts with objects that give prepared answers. They stay green when a query has a wrong column, a rule in the database refuses the row, a route is not registered, or data is saved in another form than it is read.

## How it works
Start the application, or one slice of it, inside the test with a real database of the same kind as production. Send a request to a public entry point, such as an HTTP path, a command or a message handler. Then check the answer and what was stored. Each test begins with known data and leaves nothing behind, often by running in a transaction that is rolled back. Only what you do not control is replaced, such as a payment service. No browser is needed. The name has two meanings. The narrow one, used here, tests your code with its direct neighbours.

## Fits when
- Most behaviour is a request plus stored data, as in most web applications
- Code depends on what a database, queue or file format really does

## Leave it out when
- The code only calculates; call the function with plain values in a unit test
- The risk is in the page and the browser; use a component test or end-to-end-testing
- Another team owns the service, and starting it is slow or unstable; use consumer-driven-contract-testing

## Costs
- Slower than unit tests, and the build needs a database
- Shared data or a wrong clean-up makes tests depend on each other

## Instead of it
- [End-to-End Testing](end-to-end-testing.md): Take it when the mistake can only show in a real browser with all parts running.

## Often used together in the pages
[Dependency Injection](dependency-injection.md), [Consumer-Driven Contract Testing](consumer-driven-contract-testing.md), [Seeded Randomness](seeded-randomness.md), [Architecture Fitness Function](architecture-fitness-function.md), [End-to-End Testing](end-to-end-testing.md), [Test-Driven Development](test-driven-development.md)
