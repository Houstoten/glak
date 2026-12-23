# Architecture Fitness Function

Turn an architecture decision into an automatic check that fails when a change breaks it, so that the decision stays true without relying on reviewers.

Also called: Bundle Size Budget, Architecture Test, Architectural Fitness Function, Automated Architecture Check

## Seen in these pages
- [Adopt a language, framework or library, or write it yourself](../adopt-a-framework-or-library.md): An automatic check that stops new code from importing the library you are leaving, or from importing the chosen one outside its place.
- [Choose a mix of unit, integration and end-to-end tests, and keep it stable and fast](../choose-a-mix-of-tests.md): Checks a rule about the whole repository. Such a check depends on every file, so it must run outside test selection.
- [Decide which part of the code may use which other part](../limit-what-parts-may-import.md): Runs the rule as an automatic check in the build. Kafka uses Checkstyle and Open edX uses import-linter.
- [Merge duplicated code or leave the copies](../merge-or-keep-duplicated-code.md): An automatic check that fails when copies differ, or when shared code imports something it should not know.
- [Keep related projects in one repository, or in several](../one-repository-or-several.md): An automatic check of what each part may import. It keeps parts separable while they share a repository.
- [Share one database, or let each part own its data](../share-a-database-or-own-the-data.md): An automatic check that fails when one part uses the tables of another.
- [Split a service into several, or keep one with clear parts](../split-or-keep-one-service.md): Checks the lines between parts in the build, so that one service with clear parts stays that way.
- [Add a feature to messy code, or split a huge file, without breaking it](../add-a-feature-to-messy-code.md): An automatic check that stops new import cycles, or stops new code from entering the old file while the split is unfinished.
- [Add types, a linter or strict checks to an old codebase step by step](../add-types-or-strict-checks-gradually.md): Runs the checker with the same version and settings on every change, compares the result with the accepted old errors, and fails when there is a new one.
- [Break a circular dependency between modules or services](../break-a-circular-dependency.md): A check in the build that fails when a new circle appears. Many teams do without it. Add it when circles come back, or when the language and framework do not refuse them.
- [Change a public API without breaking the programs that use it](../change-a-public-api-without-breaking-clients.md): Compares every change with the published API in the automated checks, and stops an accidental break before release.
- [Make a web application load faster and keep it fast](../cut-load-time-and-bundle-size.md): An automatic check in the build that compares the size of the first load with a limit or with the main branch.
- [Keep a growing HTTP API consistent](../keep-an-api-consistent.md): Needed when more than one team adds endpoints or outsiders use the API. Checks names, owners, descriptions and incompatible changes in the build, and allows today's exceptions only from a list.
- [Split a huge file, class or function](../split-a-huge-file-or-function.md): A check that stops new circles between the parts, or stops the old file from growing. A line limit alone cannot judge whether a split helps.
- [Upgrade a major framework version or replace a dead dependency](../upgrade-a-framework-or-replace-a-dependency.md): Automatic checks that make new deprecation warnings fail the tests and stop new code from using the old library.

## Problem
The diagram says that billing and orders are separate modules. A year later somebody tries to move billing into its own service and finds many places where orders imports billing's database classes. No single change looked wrong. Each one was small, was reviewed, and passed all tests, because tests check behaviour and not structure.

## How it works
Write the decision as something that can be measured, with a clear pass or fail, and run it where a broken result stops the change. For structure this is usually a test that reads the imports of the code and compares them with the allowed directions. The same idea works for other qualities: a limit for the bundle size, a response time under fixed load, a scan for forbidden licences, or a check in production that every service still answers when one zone is switched off. Fast checks run on every change, slow ones on a schedule. In an existing code base the rule fails many times on the first day.

## Fits when
- The same architecture rule is explained in reviews again and again
- A modular monolith or a monorepo has boundaries that the compiler does not enforce
- Many people or coding agents change the code and cannot all know the decisions

## Leave it out when
- The language can enforce the rule itself, for example with private modules or Go's internal folders; use that
- The decision is still an experiment; wait until the team would really refuse a change because of it
- Nobody can say which number or fact would show a violation; discuss it in a review instead
- The code will be thrown away soon

## Costs
- Each check needs an owner who can change or remove it when the decision changes
- Import analysis does not see connections by reflection, by a shared table or over the network

## Instead of it
- [Layered Architecture](layered-architecture.md): You are choosing the rule itself.

## Often used together in the pages
[Bounded Context](bounded-context.md), [Expand-Contract Migration](expand-contract-migration.md), [Dependency Injection](dependency-injection.md), [Branch by Abstraction](branch-by-abstraction.md), [Adapter](adapter.md), [Modular Monolith](modular-monolith.md)
