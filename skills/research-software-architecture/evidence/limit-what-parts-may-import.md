# Decide which part of the code may use which other part

Keep parts of one codebase from depending on each other's internals, so that each can be changed alone.

## In short

**Usual way:** Most teams rely on folder structure, the language's own private or internal packages, and code review. A 2017 interview study found that many practitioners check their architecture only informally. An import check in the build is a useful extra step, not the norm. It pays off when reviews keep finding the same wrong import, or when many people or agents change the code.

**Choices:**
- Write down which part may import which, and check it in the build. Fits when: Several people or agents change the code, and there is a clear order from low-level to high-level parts.
- Let other parts use only one public file per part, such as api.py. Fits when: Parts really need each other, and you want to change their insides freely.
- No rule. Fits when: The codebase is small and one person knows all of it.

**Traps:**
- **A new forbidden import fails the build.** Without the automatic check, the rule lives in a document, and each hurried change adds another exception that nobody sees.
- **The list of exceptions only gets shorter, unless someone decides otherwise.** Without review of the list, adding an exception is the easiest way to get a green build, and the rule stops meaning anything.
- **The public file of a part does not hand out its internal objects.** If api.py returns database models, other parts depend on the tables, although every import looks correct.

**Try first:** Add a direct forbidden import, one through a third module, and one inside a function. Expect: The check reports each one that your rule covers. You know which kinds it cannot see.

**Sources:**
- Architecture consistency: state of the practice, challenges and requirements: "many practitioners apply informal AC approaches as there are barriers for adopting more formal and explicit approaches" https://bura.brunel.ac.uk/handle/2438/14795
- The team at Shopify, a platform for online shops, that wrote the import checker Packwerk for its large Rails application, 2024: Shopify listed old violations as exceptions and planned to remove them. The lists grew with new features. The team cleaned one base package completely, which took many months, and it still did not run alone, because the tool cannot see every dependency. The option to allow only public files was removed from the tool, because people then thought about public files and not about dependencies. https://railsatscale.com/2024-01-26-a-packwerk-retrospective/
- apache/kafka: An allow-list of imports for each package, checked in the build with Checkstyle. https://github.com/apache/kafka/blob/c6b16783a5f4/checkstyle/import-control.xml#L23
- openedx/openedx-platform: Each app offers its functions in api.py. An import check enforces this for some apps, and layers for others. https://github.com/openedx/openedx-platform/blob/ad395e648746/docs/decisions/0002-inter-app-apis.rst#L12-L19

## Choices
- **Write down which part may import which, and check it in the build.** Fits when: Several people or agents change the code, and there is a clear order from low-level to high-level parts. Costs: The list must be kept up to date. Old violations need an exceptions list.
- **Let other parts use only one public file per part, such as api.py.** Fits when: Parts really need each other, and you want to change their insides freely. Costs: Extra functions that only pass data on. The database models of a part can no longer be used directly elsewhere.
- **No rule.** Fits when: The codebase is small and one person knows all of it. Costs: Nothing today. Dependencies grow without anyone deciding on them.

## What most teams do
Most teams rely on folder structure, the language's own private or internal packages, and code review. A 2017 interview study found that many practitioners check their architecture only informally. An import check in the build is a useful extra step, not the norm. It pays off when reviews keep finding the same wrong import, or when many people or agents change the code.

**The examples below:** Both examples go further than most teams. Open edX, with a public api.py and a check for some apps, is a form that an ordinary team can copy, while Kafka's long import list belongs to a very large codebase.
- Architecture consistency: state of the practice, challenges and requirements (study): "many practitioners apply informal AC approaches as there are barriers for adopting more formal and explicit approaches" Interviews with 19 experienced engineers, published in 2017; AC means keeping the code consistent with the planned architecture. https://bura.brunel.ac.uk/handle/2438/14795
- Go documentation, organizing a Go module (official docs): "It’s recommended to keep packages in internal as much as possible." Go recommends its built-in folder for private code, and the compiler enforces it without another tool. https://go.dev/doc/modules/layout

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **The team at Shopify, a platform for online shops, that wrote the import checker Packwerk for its large Rails application, 2024:** Shopify listed old violations as exceptions and planned to remove them. The lists grew with new features. The team cleaned one base package completely, which took many months, and it still did not run alone, because the tool cannot see every dependency. The option to allow only public files was removed from the tool, because people then thought about public files and not about dependencies. "the rate at which Packwerk was identifying problems to its users vastly outpaced their capacity to actually fix them" **For you:** Start with a few rules for the lowest part of the code. Run the tests of that part alone, because a check with no violations does not prove that it is independent. https://railsatscale.com/2024-01-26-a-packwerk-retrospective/
- **David Seddon of Kraken Technologies, software for energy companies, with about 400 developers. He wrote the checker Import Linter, 2023:** Kraken agreed on three layers, but talking about them was not enough. A check in each pull request now stops forbidden imports, and the number of exceptions is shown as a chart. Years later 15 exceptions were left. One side effect is more code in the upper layers, because the core is harder to change. "Developers would often accidentally introduce layering violations. We needed to enforce it somehow" **For you:** The method also fits a small team. Begin with one order of two or three layers, and count the exceptions so that everybody sees whether they get fewer. https://blog.europython.eu/kraken-technologies-how-we-organize-our-very-large-pythonmonolith/

## Patterns in it
- [Layered Architecture](patterns/layered-architecture.md): Gives the parts an order, so that a rule can say which may import which.
- [Modular Monolith](patterns/modular-monolith.md): Keeps parts of one program separate, each with its own public interface.
- [Architecture Fitness Function](patterns/architecture-fitness-function.md): Runs the rule as an automatic check in the build. Kafka uses Checkstyle and Open edX uses import-linter.
- [Facade](patterns/facade.md): The one public file of a part, such as api.py. Other parts use it and never the files behind it.
- [Architecture Decision Records](patterns/architecture-decision-records.md): Open edX wrote its rule for calls between apps, and the reason, as a decision record in the repository.

## Related pages
- [Share one database, or let each part own its data](share-a-database-or-own-the-data.md)
- [Split a service into several, or keep one with clear parts](split-or-keep-one-service.md)
- [Adopt a language, framework or library, or write it yourself](adopt-a-framework-or-library.md)
- [Add a feature to messy code, or split a huge file, without breaking it](add-a-feature-to-messy-code.md)

## How it fits together
Our summary, not evidence.
1. Draw the real imports between the parts with a tool. Do not start from the diagram that people remember.
2. Choose the few rules that matter most, such as "nothing imports the web layer" or "billing is used only through its public file". Write the reason beside each rule. Run the tests of a part alone too, because a check without violations does not prove that the part is independent.
3. Put the rules into a check that runs in the build and on a developer's machine. The message must say what to use instead.
4. List today's violations one by one as exceptions, so that the check can be switched on now. Avoid wildcards, because they also let new violations through.
5. Try the check with an import that must fail, also through a third module and inside a function.
6. Remove exceptions one at a time. Often a shared piece of code has to move to a lower part. If two parts need each other, move the common piece out or join them.
7. Treat a change of the rules as a design change that someone reviews. A new exception needs a reason.

## What must stay true
- **A new forbidden import fails the build.** Without the automatic check, the rule lives in a document, and each hurried change adds another exception that nobody sees.
- **The list of exceptions only gets shorter, unless someone decides otherwise.** Without review of the list, adding an exception is the easiest way to get a green build, and the rule stops meaning anything.
- **The public file of a part does not hand out its internal objects.** If api.py returns database models, other parts depend on the tables, although every import looks correct.

## Tests worth having
- **Forbidden import:** Add a direct forbidden import, one through a third module, and one inside a function. Expect: The check reports each one that your rule covers. You know which kinds it cannot see.
- **Old exception:** Remove one import that is on the list of exceptions, but leave the entry. Expect: The check reports that the entry is no longer needed.
- **Imports that the tool cannot see:** Load a class of another part by its name in a string, or read its table with SQL. Expect: The import check does not find it. Another check or a reviewer does.

## apache/kafka
Apache Kafka, a distributed event log. License: Apache-2.0.

**Chose:** An allow-list of imports for each package, checked in the build with Checkstyle.

**Limits of this example:** Kafka is infrastructure written in Java, with many packages and long release cycles. A small web service needs a much shorter list. The first rule in the file is a default, and several later sections allow what it forbids.

**Code and documents:**
- A change of the rules is treated as an architecture decision. https://github.com/apache/kafka/blob/c6b16783a5f4/checkstyle/import-control.xml#L23
- An example of a rule that the code alone cannot show, because it is about something that must not exist. https://github.com/apache/kafka/blob/c6b16783a5f4/checkstyle/import-control.xml#L37-L38
- One of the exceptions. The shell tool may import the server packages. https://github.com/apache/kafka/blob/c6b16783a5f4/checkstyle/import-control.xml#L273-L278

**What the authors wrote** (the part after the quote is our reading):
- 2015-02-03 (commit): "KAFKA-1915: Add checkstyle for java code." The check was added in 2015 and is still in use, so the project found it worth keeping. The commit gives no reason. https://github.com/apache/kafka/commit/1c6d5bbac672

## openedx/openedx-platform
Open edX, a large Django application for online courses. License: AGPL-3.0-only.

**Chose:** Each app offers its functions in api.py. An import check enforces this for some apps, and layers for others.

**Limits of this example:** The decision is from 2019 and the first check from 2022. It covers only the listed apps, and many old violations are still ignored in the configuration. Some of these exceptions use wildcards, so new imports of the same kind pass too.

**Code and documents:**
- The problem that led to the rule. Apps used each other's internals. https://github.com/openedx/openedx-platform/blob/ad395e648746/docs/decisions/0002-inter-app-apis.rst#L12-L19
- The rule itself, including that database models stay private. https://github.com/openedx/openedx-platform/blob/ad395e648746/docs/decisions/0002-inter-app-apis.rst#L24-L31
- How to start in old code. Existing violations are listed, so that the check can run and other new ones fail. https://github.com/openedx/openedx-platform/blob/ad395e648746/pyproject.toml#L703-L709
- The second kind of rule, an order of layers for some apps. https://github.com/openedx/openedx-platform/blob/ad395e648746/pyproject.toml#L825-L830

**What the authors wrote** (the part after the quote is our reading):
- 2022-09-29 (pull request, merged): "In order to empower refactoring, restructuring, and extraction of edx-platform code" The author wants to see and limit what depends on what, so that later refactoring is possible. Existing violations were ignored at first. https://github.com/openedx/openedx-platform/pull/31062
- 2023-03-10 (pull request, merged): "which has found 14 additional existing imports (mostly from cms to lms) that shouldn't be there" The stricter check found unwanted imports between the two main applications that the first, narrower check had missed. https://github.com/openedx/openedx-platform/pull/31903
- 2025-04-23 (pull request, merged): "We have a lot of new apps that are inter-dependent, and it has the potential to create a bit of a mess." The author saw a risk with new apps, before it became a problem, and added an order of layers for them. https://github.com/openedx/openedx-platform/pull/36581

## Lessons
- Open edX wrote its rule in 2019 and added checks from 2022. A stricter check in 2023 found 14 more unwanted imports that the first one had missed.
- Start with the current violations as exceptions, so that the check can be switched on at once. List them exactly, because a wildcard also excuses new ones.

## What this does not show
Neither project publishes numbers that show fewer defects or faster work because of these rules. The flow, invariants and tests are our own summary.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/limit-what-parts-may-import/
