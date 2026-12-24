# Choose a mix of unit, integration and end-to-end tests, and keep it stable and fast

Decide at which level to test each behaviour. A unit test checks one piece of code alone. An integration test checks several parts together, for example an HTTP request and the database. An end-to-end test drives the whole running system, usually in a browser. Also decide what to do with unreliable tests, slow test runs, snapshots and coverage.

## In short

**Usual way:** The usual setup is mainly unit and request-level tests, a few browser tests for the main journeys, and a full run on each change. The full run on each change is our judgement. In a 2023 survey, unit tests were the most common type, present in 63 percent of projects. The exact mix differs by framework, and no ratio is a standard. Consider test selection or splitting when people stop waiting for the full run.

**Choices:**
- Mostly unit tests, fewer at each higher level. Fits when: Much of the logic can run without a database or browser, or full runs are already slow.
- Mostly integration tests through the public API. Fits when: The API is stable, most behaviour is a request plus stored data, and the test database is fast.
- A small set of end-to-end tests, next to either mix. Fits when: A journey needs the browser, server and database to agree, such as sign-up, login or payment, or it depends on real browser behaviour such as focus and copy-paste.
- Run only the tests a change can affect, and all tests before merge. Fits when: The full run is too slow or too expensive for every push.

**Traps:**
- **A new test has been seen to fail for the reason it was written.** A test with a weak check stays green when the feature breaks. Coverage does not show this, because the line was executed.
- **The complete suite runs on the code that will be merged, whatever the selection chose.** A wrong selection rule lets a broken change into the main branch, and the next unrelated change gets the blame.
- **Every retry and every quarantined test stays visible, and quarantine ends on a date. (Quarantine means that a test's failure does not block others.)** Retries hide a real race in the product. The quarantine list becomes a place where tests are forgotten.
- **Tests pass alone and in any order.** Splitting or selecting tests changes their order, and tests that depended on old data start to fail.

**Try first:** Remove the condition that a new test protects, and run the test. Expect: The test fails with a message about that behaviour.

**Sources:**
- TechRepublic report on the JetBrains State of Developer Ecosystem 2023: "Unit tests still make up the biggest piece of the testing puzzle, reportedly present in 63% of the software projects" https://www.techrepublic.com/article/jetbrains-state-of-developer-ecosystem-2023-automated-testing-wins/
- David Heinemeier Hansson of 37signals, about the email service HEY, 2024: HEY had about 300 tests that drive a browser. They were slow and often failed without a real fault. The company decided to keep only a much smaller number, test the rules at lower levels, and check the interface by hand. https://world.hey.com/dhh/system-tests-have-failed-d90af718
- PostHog/posthog: Many cheap tests, and browser tests only where nothing cheaper can prove the behaviour. Affected tests run on pull requests, and the full run comes in the merge queue. https://github.com/PostHog/posthog/blob/91bf421c3992/playwright/README.md#L45-L62
- zulip/zulip: Mostly integration tests on the server, through the same HTTP API that the clients use. Plain Node.js tests for most frontend code, and a small browser suite. https://github.com/zulip/zulip/blob/4351355c35c1/docs/testing/philosophy.md#L84-L111
- gitlabhq/gitlabhq: Mostly unit tests, with a published share for each level. Predicted tests run before approval, and all tests after approval. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/doc/development/testing_guide/testing_levels.md#L18-L23

## Choices
- **Mostly unit tests, fewer at each higher level.** Fits when: Much of the logic can run without a database or browser, or full runs are already slow. Costs: Tests of small internal functions break when you restructure the code. Unit tests alone miss mistakes in how the parts are connected.
- **Mostly integration tests through the public API.** Fits when: The API is stable, most behaviour is a request plus stored data, and the test database is fast. Costs: You must keep investing in test speed and isolation. A failure points to a request, not to one function.
- **A small set of end-to-end tests, next to either mix.** Fits when: A journey needs the browser, server and database to agree, such as sign-up, login or payment, or it depends on real browser behaviour such as focus and copy-paste. Costs: The slowest and least stable tests. Each one needs waiting logic and an owner.
- **Run only the tests a change can affect, and all tests before merge.** Fits when: The full run is too slow or too expensive for every push. Costs: The selection can miss tests. It needs rules for falling back to the full run, and one full run that nobody can skip.
- **Run all tests on every change.** Fits when: The full run is fast enough. Start here. Costs: Time and machines grow with the suite.

## What most teams do
The usual setup is mainly unit and request-level tests, a few browser tests for the main journeys, and a full run on each change. The full run on each change is our judgement. In a 2023 survey, unit tests were the most common type, present in 63 percent of projects. The exact mix differs by framework, and no ratio is a standard. Consider test selection or splitting when people stop waiting for the full run.

**The examples below:** Zulip, with tests through its API and few browser tests, is close to what the Rails guide recommends for ordinary features. PostHog and GitLab need test selection because their suites are very large.
- TechRepublic report on the JetBrains State of Developer Ecosystem 2023 (survey): "Unit tests still make up the biggest piece of the testing puzzle, reportedly present in 63% of the software projects" In 2023, unit tests were the type that respondents reported most often. https://www.techrepublic.com/article/jetbrains-state-of-developer-ecosystem-2023-automated-testing-wins/
- Rails Guides, testing (official docs): "For most features, integration tests provide a better balance of coverage and maintainability." Rails recommends browser tests only for important journeys and integration tests for most features. https://guides.rubyonrails.org/testing.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **David Heinemeier Hansson of 37signals, about the email service HEY, 2024:** HEY had about 300 tests that drive a browser. They were slow and often failed without a real fault. The company decided to keep only a much smaller number, test the rules at lower levels, and check the interface by hand. "I've wasted far more time getting system tests to work reliably than I have seen dividends from bugs caught." **For you:** Keep a few browser tests that show that the application starts and the main paths work. Testing by hand needs people with time for it, so do not copy that part without a plan. https://world.hey.com/dhh/system-tests-have-failed-d90af718
- **Shopify, an online shop platform, about its largest mobile app, 2026:** The tests failed so often that Shopify took them out of the checks for pull requests. It then built its own layer that forces a check after every step and finds buttons on the screen as a user does. Successful test runs rose from 50% to 98%, and the tests block again. "it was blocking more good PRs than bad ones" **For you:** Unstable tests often come from fixed waiting times and missing checks, not from the level itself. A small team can forbid fixed waits and run each new test several times, without building such a tool. https://shopify.engineering/mobile-e2e-testing
- **Spotify, a music service with many small services, 2018:** For small services the team wrote mostly tests that start the service with a real database and call its API. A test run took seconds instead of milliseconds. A failure was harder to trace. Complex parts, such as reading build logs, kept their own small tests. "Now we are able to refactor the internals without touching any tests." **For you:** If your code is mostly requests and stored data, start with tests through the API. Add unit tests where one piece has many cases. https://engineering.atspotify.com/2018/1/testing-of-microservices

## Patterns in it
- [Dependency Injection](patterns/dependency-injection.md): Passes the clock, database and outside clients into the code, so that more behaviour can be tested at a cheap level.
- [Consumer-Driven Contract Testing](patterns/consumer-driven-contract-testing.md): Checks the agreement between two services without starting both in one end-to-end test.
- [Architecture Fitness Function](patterns/architecture-fitness-function.md): Checks a rule about the whole repository. Such a check depends on every file, so it must run outside test selection.
- [End-to-End Testing](patterns/end-to-end-testing.md): The small group of browser tests for journeys such as sign-up, login and payment.
- [Integration Testing](patterns/integration-testing.md): The choice "mostly integration tests through the public API", with Zulip as the example.
- [Test-Driven Development](patterns/test-driven-development.md): Supplies one rule of that page, that a new test has been seen to fail for the reason it was written.
- [Visual Regression Testing](patterns/visual-regression-testing.md): Covers the look of shared components, which unit and integration tests cannot see. A person approves each new picture.

## Related pages
- [Test code that needs a database or an outside service](test-code-that-needs-a-database-or-service.md)
- [Add a feature to messy code, or split a huge file, without breaking it](add-a-feature-to-messy-code.md)
- [Break a circular dependency between modules or services](break-a-circular-dependency.md)
- [Split a huge file, class or function](split-a-huge-file-or-function.md)

## How it fits together
Our summary, not evidence.
1. For each behaviour, name the mistake the test should catch. Choose the cheapest level where that mistake would be visible to a caller.
2. Put the many input variations at that cheap level. Keep at least one test through the real entry point, so that you notice if the code is no longer called.
3. Write end-to-end tests only for journeys that no lower level can prove. Prepare their data through the API, not by clicking.
4. In browser tests, wait for a visible condition, never for a fixed time. Run a new one many times before you merge it.
5. Measure the run before you speed it up. Compare set-up time with test time, then split by measured duration, not by file count.
6. When selecting tests, run everything if a file is not understood, if configuration changed, or if the selection is empty. Run the full suite before merge. Put the quick checks first, so that most mistakes show within a few minutes, and let the slow group run after them.
7. If a test fails and then passes on the same commit, record it. Give it an owner and an end date. Then fix it, move it to a cheaper level, or delete it.
8. Use coverage (the share of lines that the tests execute) to find untested changes. Do not use it as proof that the tests check anything.

## What must stay true
- **A new test has been seen to fail for the reason it was written.** A test with a weak check stays green when the feature breaks. Coverage does not show this, because the line was executed.
- **The complete suite runs on the code that will be merged, whatever the selection chose.** A wrong selection rule lets a broken change into the main branch, and the next unrelated change gets the blame.
- **Every retry and every quarantined test stays visible, and quarantine ends on a date. (Quarantine means that a test's failure does not block others.)** Retries hide a real race in the product. The quarantine list becomes a place where tests are forgotten.
- **Tests pass alone and in any order.** Splitting or selecting tests changes their order, and tests that depended on old data start to fail.

## Tests worth having
- **Break the guarded line:** Remove the condition that a new test protects, and run the test. Expect: The test fails with a message about that behaviour.
- **Selection miss:** Change a file with an unusual link to the tests, such as a template, a shared fixture, a lock file or a generated file. Expect: The related tests or the full suite run. The result is never an empty run that counts as passed.
- **Quarantine hides a real break:** Break a feature whose only test is in quarantine. Expect: The failure is still reported. A stricter design runs the test again and blocks if it fails every time.
- **Random order:** Run the suite several times in random order, and one file alone. Expect: The results are the same each time.

## PostHog/posthog
PostHog, a product analytics application with a Django and Node.js backend and a React frontend. License: MIT, except for the ee directory.

**Chose:** Many cheap tests, and browser tests only where nothing cheaper can prove the behaviour. Affected tests run on pull requests, and the full run comes in the merge queue.

**Limits of this example:** Much of this tooling only makes sense for a very large suite. One pull request counts about 27,000 backend tests in one part. Even the full run skips the main Django tests if path rules say that a change inside one product cannot reach them. Retries still exist. The numbers below are the authors' own, for their machines.

**Code and documents:**
- The written rule for end-to-end tests. They are for journeys across frontend, network, backend and data stores, and each new one must be justified in the pull request. https://github.com/PostHog/posthog/blob/91bf421c3992/playwright/README.md#L45-L62
- Put the variations on a plain function, and keep one test that proves the real code still calls it. https://github.com/PostHog/posthog/blob/91bf421c3992/.agents/skills/writing-tests/SKILL.md#L128-L147
- The snapshot rule. A snapshot is a saved output that the test compares with. Keep it small and intentional, or check specific fields. https://github.com/PostHog/posthog/blob/91bf421c3992/.agents/skills/writing-tests/SKILL.md#L236-L237
- A quarantine entry in the repository's own list lasts at most 30 days. After that the test blocks again, and a stale entry fails a check. A second, external tool also quarantines tests. https://github.com/PostHog/posthog/blob/91bf421c3992/tools/hogli-commands/hogli_commands/quarantine/core.py#L74-L96
- Frontend selection falls back when the configuration changes, too many files change, or a file is outside the import graph. A ready pull request then runs everything, and a draft waits. https://github.com/PostHog/posthog/blob/91bf421c3992/.github/scripts/jest-select.js#L22-L73
- Selection runs on drafts and ready pull requests. The run in the merge queue is the full one. https://github.com/PostHog/posthog/blob/91bf421c3992/docs/internal/ci-things-already-tried.md#L239-L260

**What the authors wrote** (the part after the quote is our reading):
- 2026-12-04 (pull request, merged): "none of them caught a real regression in 30 days" The authors deleted 15 browser test files whose API behaviour backend tests already checked, and moved the form checks to cheaper tests. They also list what is no longer tested. https://github.com/PostHog/posthog/pull/147927
- 2026-08-10 (pull request, merged): "stayed green even with the fix reverted" The limit of moving tests down. One browser test could not be replaced, because the simulated browser did not show the bug. They found this by undoing the fix and running the cheaper test. https://github.com/PostHog/posthog/pull/80641
- 2026-02-05 (pull request, merged): "With 4 shards we spend" Splitting the browser tests over four machines was undone. By the authors' numbers, set-up took 7.5 minutes per machine and all tests about 4 minutes, so it saved 3 minutes of waiting and cost about 22 more minutes of computing. https://github.com/PostHog/posthog/pull/46853
- 2026-06-22 (pull request, merged): "each shard imports only the files its tests live in" Splitting did pay for the long backend suite. The split uses recorded durations of the tests that really run in that part. The authors measured loading time per machine falling from about 44 to 9 seconds. https://github.com/PostHog/posthog/pull/64783
- 2026-08-19 (pull request, merged): "Any file anywhere can break them." Selection had skipped checks that read the whole repository, and the main branch broke. Those checks now run in a separate job on every backend change. https://github.com/PostHog/posthog/pull/84370
- 2026-03-17 (pull request, merged): "When flaky snapshots update on unrelated changes, devs get confused by unexpected commits and noise in their PRs." Automatic updates of saved screenshots were the default. This change made a person ask for them with a label. The workflows we read no longer use that label. A person now approves the pictures in a review tool, and a bot then commits the new baseline. https://github.com/PostHog/posthog/pull/51388
- 2026-11-20 (commit): "Trunk quarantines a test, not a failure" Quarantine also hid real breaks in those tests. A masked backend failure now runs again with two retries, and blocks if it never passes. https://github.com/PostHog/posthog/commit/2b3b31cf5cd7

## zulip/zulip
Zulip, a team chat server with a Django backend and a TypeScript web client. License: Apache-2.0.

**Chose:** Mostly integration tests on the server, through the same HTTP API that the clients use. Plain Node.js tests for most frontend code, and a small browser suite.

**Limits of this example:** This choice depends on a fast suite. The goal is about one minute for the backend, and we did not measure it. The coverage rule still has a list of excepted files. Some unreliable browser tests were deleted without finding the cause.

**Code and documents:**
- The reason for testing through stable interfaces. Tests of internal functions must be edited at every restructuring. https://github.com/zulip/zulip/blob/4351355c35c1/docs/testing/philosophy.md#L84-L111
- The choice itself, and that the authors invest in speed so that they can keep testing this way. https://github.com/zulip/zulip/blob/4351355c35c1/docs/testing/philosophy.md#L157-L173
- Browser tests are for navigation such as login, and for browser behaviour such as copy and paste or keyboard shortcuts. https://github.com/zulip/zulip/blob/4351355c35c1/docs/testing/testing-with-puppeteer.md#L3-L8
- The full run with coverage fails if a file that must have full line coverage loses it. A comment can exclude a line on purpose. https://github.com/zulip/zulip/blob/4351355c35c1/tools/test-backend#L495-L509

**What the authors wrote** (the part after the quote is our reading):
- 2023-09-21 (commit): "I don't think this settings panel is a high-value place for end-to-end testing." An unreliable browser test was deleted, not repaired, because of what it protected. https://github.com/zulip/zulip/commit/12dd6c44a2dc
- 2022-03-03 (commit): "It is possible that this reflects an actual problem in our system when you update passwords." An unreliable test may be right. The author removed the test step anyway and wrote down the doubt. Another commit on the same date brought it back at the end of the run. https://github.com/zulip/zulip/commit/353d0f9e4fd4

## gitlabhq/gitlabhq
GitLab, a large Ruby on Rails application for code hosting and pipelines. This is the GitHub copy of its repository. License: MIT, except for the parts marked otherwise.

**Chose:** Mostly unit tests, with a published share for each level. Predicted tests run before approval, and all tests after approval.

**Limits of this example:** The shares are estimates from February 2025 and count tests, not time or found bugs. Its "unit" level includes model and service tests, which may use the database. The recent commits in the GitHub copy have no useful messages, so we show no history.

**Code and documents:**
- About 76% unit, 20% integration, 4% browser tests inside the application, and 0.24% end-to-end tests of the whole system. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/doc/development/testing_guide/testing_levels.md#L18-L23
- Selection before approval, and the full unit and integration suites before merge. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/doc/development/pipelines/_index.md#L37-L42
- Tests are split over parallel jobs with a file of measured durations that a scheduled run updates. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/doc/development/pipelines/_index.md#L671-L694
- A quarantined test is skipped in the pipeline and must link to an issue. This differs from PostHog, where a masked backend failure runs again. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/doc/development/testing_guide/quarantining_tests.md#L13-L25
- Coverage is checked on changed code. The same page admits that the check can fail wrongly. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/doc/development/pipelines/_index.md#L607-L613

## Lessons
- Do not copy a ratio. Zulip and GitLab made different choices and wrote down why. Ask two questions instead: what is the cheapest level that shows this mistake, and which interface will stay stable.
- When you move a test to a cheaper level, break the code and see if the cheaper test fails. PostHog kept a browser test because it did not.
- Count set-up time before you split tests over machines. PostHog gained from splitting its long backend suite, and undid it for its short browser suite.
- Selection needs a full run behind it, and a separate place for checks that read the whole repository.
- Treat an unreliable test as a possible bug first. Quarantine it only with an owner and an end date. You may delete it when you can say what is no longer covered.
- Check coverage on changed code, or on files that already reached the target. A target for the whole project invites tests that check nothing.

## What this does not show
We found no comparison of the same project with two different mixes. No example shows how many production bugs each level caught, except PostHog's 30-day count for the deleted tests. The run times and savings are the authors' own numbers. We read the code and documents, and did not run the suites. The advice against a coverage target for the whole project is our judgement. Mobile applications and load tests are not covered. For databases and outside services in tests, see test-code-that-needs-a-database-or-service.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/choose-a-mix-of-tests/
