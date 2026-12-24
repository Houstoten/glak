# End-to-End Testing

Drive the running application the way a user does, usually in a real browser, to check that the most important journeys work through all parts together.

Also called: E2E Tests, Browser Tests, UI Tests, System Tests, Playwright Tests, Cypress Tests

## Seen in these pages
- [Choose a mix of unit, integration and end-to-end tests, and keep it stable and fast](../choose-a-mix-of-tests.md): The small group of browser tests for journeys such as sign-up, login and payment.
- [Animate a web page without slowing it down](../animate-a-web-page-without-slowing-it.md): Opens the page in a real browser with a fixed seed and clock, and compares pictures. Also checks that links under the effect can be clicked.

## In a real project: PostHog/posthog
PostHog, a product analytics application with a web frontend, a backend and several data stores.

- What it does: Browser tests are only for journeys where all parts must agree. Everything that a cheaper test can show must be written there, and a new browser test needs a reason in the pull request.
- Limits: The strict rule comes from a very large test suite. A small product can begin with a few browser tests and no such process.
- What belongs in this suite, what does not, and why it stays small. https://github.com/PostHog/posthog/blob/91bf421c3992/playwright/README.md#L49-L62
- Find elements by role or test id, and check changes on the screen. https://github.com/PostHog/posthog/blob/91bf421c3992/playwright/README.md#L64-L76
- 2026-12-04 (pull request, merged): "none of them caught a real regression in 30 days" The team deleted 15 browser test files whose behaviour cheaper tests already checked. Ask from time to time what a slow test has found. https://github.com/PostHog/posthog/pull/147927

## Problem
All tests of single parts pass, but nobody can log in, because the page sends a field that the server has renamed. Tests of one part cannot see mistakes in the connection between page, server, database and settings, or in behaviour that only a real browser has.

## How it works
Start the whole application with a test database. A tool such as Playwright or Cypress opens a browser, clicks and types, and checks what a user would see. Write such tests for a few journeys whose failure would hurt most, such as sign-up, login and payment. Leave the many variations to cheaper tests. Each test creates its own data, normally through the API. It finds elements by their role or label and waits until an expected result is visible. Services of other companies are replaced or run in their test mode.

## Fits when
- A journey crosses page, server and stored data, and its failure costs money or trust
- The behaviour depends on the browser, such as focus, keyboard shortcuts or redirects

## Leave it out when
- An integration test through the API, or a component test, would show the same mistake. Write that first
- You want to cover all input errors and combinations of a form
- Nobody will repair unstable tests. A suite that people ignore only costs time

## Costs
- The slowest tests, and the most likely to fail without a real mistake
- A failure says that a journey is broken, not where

## Instead of it
- [Integration Testing](integration-testing.md): Take it when the mistake would already show in the answer of the server or in the stored data. It is faster and points closer to the fault.
- [Consumer-Driven Contract Testing](consumer-driven-contract-testing.md): Take it when only the agreement between two services is in doubt.

## Often used together in the pages
[Visual Regression Testing](visual-regression-testing.md), [Dependency Injection](dependency-injection.md), [Architecture Fitness Function](architecture-fitness-function.md), [Consumer-Driven Contract Testing](consumer-driven-contract-testing.md), [Integration Testing](integration-testing.md), [Test-Driven Development](test-driven-development.md)
