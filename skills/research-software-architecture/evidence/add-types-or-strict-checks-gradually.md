# Add types, a linter or strict checks to an old codebase step by step

Switch on a type checker, a linter (a tool that reports suspicious code) or a stricter setting in a codebase that breaks its rules in thousands of places. New code must obey the rules from the first day, and old code is fixed over time without changing what the program does.

## In short

**Usual way:** Most teams excuse the old errors and let the build stop new ones. ESLint has this built in for a whole project, and the guide of mypy starts with a part of the code and ignores errors in modules that are not ready. So we are fairly sure that this is the normal way for a tool on an old codebase. We found no survey of how many teams do it or finish the old errors. Give the list owners and an order when it has not become shorter for months.

**Simpler option:** Use what the tool already offers. Put its version and settings in the repository, let it write today's errors into a file (often called a baseline or suppressions file), commit that file, and let the build fail on every error that is not in it. ESLint and PHPStan can write such a file. mypy and TypeScript have no such command, so list the old modules in the configuration of mypy, or switch on one strict TypeScript option at a time. This stops being enough when nobody reduces the list. Then give parts of it to owners and choose an order.

**Too much when:** The tool reports so few errors that you can fix and review them in a few days. Fix them and switch the rule on for everything. The code will be deleted soon or is no longer changed. Leave it out of the check and say so in the configuration.

**Traps:**
- **A change cannot add a new error of a kind that is already checked.** Without architecture-fitness-function in the build, people fix old errors while others add new ones, and the number never falls.
- **The list of accepted old errors only gets shorter, except in a reviewed change of the tool or the rules.** Without a check on the list itself, adding a line to it becomes the quickest way to a green build.
- **A type is a fact that the program has checked or created, not a wish.** Without a check before the data-transfer-object is made, the code says "number" and the partner sends text. The checker is silent and the program fails later.
- **Adding types does not change what users see.** Without small separate changes, a "harmless" default value for a missing field hides an error that used to be visible, and nobody finds the change that did it.

**Try first:** Add one new violation to a file that already has accepted errors. Expect: The build fails and names the place. If it does not, your list hides whole modules. Also fix one old error in the same change, to see whether your tool notices the exchange.

**Sources:**
- ESLint documentation, Bulk Suppressions: "While the rule will be enforced for new code, the existing violations will not be reported." https://eslint.org/docs/latest/use/suppressions
- Figma, a design tool. 30 engineers helped at various times., 2020: Switching on strictNullChecks gave over 4000 errors in about 1162 files. Figma kept a list of files that must pass and added a file only when all its imports were on the list. One import circle of more than 500 files had to be broken first. The work caused a few regressions. https://www.figma.com/blog/inside-figma-a-case-study-on-strict-null-checks/
- zulip/zulip: In release 1.8.0 the check for missing values is on for everybody, followed by modules where it is switched off. Our own count is 68 such entries here (April 2018) and 36 in release 2.0.0 (March 2019). https://github.com/zulip/zulip/blob/a6a5636a326d/mypy.ini#L4-L16
- getsentry/sentry: The start of the list of modules whose errors were ignored, in release 23.6.0. https://github.com/getsentry/sentry/blob/d9d20137f236/pyproject.toml#L140-L146
- grafana/grafana: The accepted old errors, as a number for each file and rule. https://github.com/grafana/grafana/blob/afa73bbc3b76/eslint-suppressions.json#L1-L6

## Fits when
- The code works and is still being changed, but the tool reports far more errors than you can fix in one change.
- Bugs such as a missing value, a wrong argument or a misspelled field reach production, and a tool could have found them.
- You want a stricter mode of a tool that you already run, or a new version of the tool reports new errors.

## Too much when
- The tool reports so few errors that you can fix and review them in a few days. Fix them and switch the rule on for everything.
- The code will be deleted soon or is no longer changed. Leave it out of the check and say so in the configuration.
- The rule is only about formatting. Let a formatter rewrite all files in one separate change.

## Simpler option
Use what the tool already offers. Put its version and settings in the repository, let it write today's errors into a file (often called a baseline or suppressions file), commit that file, and let the build fail on every error that is not in it. ESLint and PHPStan can write such a file. mypy and TypeScript have no such command, so list the old modules in the configuration of mypy, or switch on one strict TypeScript option at a time. This stops being enough when nobody reduces the list. Then give parts of it to owners and choose an order.

## What most teams do
Most teams excuse the old errors and let the build stop new ones. ESLint has this built in for a whole project, and the guide of mypy starts with a part of the code and ignores errors in modules that are not ready. So we are fairly sure that this is the normal way for a tool on an old codebase. We found no survey of how many teams do it or finish the old errors. Give the list owners and an order when it has not become shorter for months.

**The examples below:** Grafana follows the usual way with the suppressions file of ESLint, and Zulip follows it with a list of modules in the mypy settings. Sentry's own scripts and its last step, one change of more than two thousand files, fit a very large codebase and are not needed by an ordinary team.
- ESLint documentation, Bulk Suppressions (official docs): "While the rule will be enforced for new code, the existing violations will not be reported." The most common linter for JavaScript has the baseline built in. https://eslint.org/docs/latest/use/suppressions
- mypy documentation, Using mypy with an existing codebase (official docs): "you’ll want to make sure to run mypy as part of your Continuous Integration (CI) system as soon as possible" The guide starts with a small part of the code, runs the check in every build early, and adds types over time. https://mypy.readthedocs.io/en/stable/existing_code.html
- Typed Python in 2024 (survey by Meta, Microsoft and JetBrains) (survey): "88% of respondents “Always” or “Often” use Types in their Python code." Types were common among the people who answered in 2024. People who like types were probably more willing to answer. https://engineering.fb.com/2024/12/09/developer-tools/typed-python-2024-survey-meta/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Figma, a design tool. 30 engineers helped at various times., 2020:** Switching on strictNullChecks gave over 4000 errors in about 1162 files. Figma kept a list of files that must pass and added a file only when all its imports were on the list. One import circle of more than 500 files had to be broken first. The work caused a few regressions. "having a “progress bar” that even occasionally moves backward is not fun" **For you:** Look at import circles before you plan the order, because a file cannot be strict before the files it imports. Figma also restructured code during the work, which this page advises against, and accepted some new bugs for types that people can trust. https://www.figma.com/blog/inside-figma-a-case-study-on-strict-null-checks/
- **Mixmax, a sales email product with many small repositories, 2021:** Four engineers set up the tools and converted the first dozen repositories in two days. The rest went into normal sprints, and 38 of the 58 most active ones were done when the article was written. They left strictNullChecks out at first and added it later. "We learned that noImplicitAny probably doesn’t pay off, and useUnknownInCatchVariables definitely doesn’t, at least for us." **For you:** Try the settings on the first few modules and keep only the rules that find real problems. Go through the errors in pairs, one for types and one for changes of behaviour. https://www.mixmax.com/engineering/typescriptifying-our-flow-code-tools-and-lessons-learned
- **David Heinemeier Hansson of 37signals, the makers of Basecamp and the Turbo library, 2023:** 37signals removed TypeScript from the next big version of its open-source library Turbo. The reasons given are the extra compile step and the author's dislike of type code. The article gives no numbers about bugs or speed. "Things that should be easy become hard, and things that are hard become `any`." **For you:** This is a matter of taste, not a measurement. It still shows that types cost effort every day, so stop at the level where your team sees a use. https://world.hey.com/dhh/turbo-8-is-dropping-typescript-70165c01

## Patterns in it
- [Architecture Fitness Function](patterns/architecture-fitness-function.md): Runs the checker with the same version and settings on every change, compares the result with the accepted old errors, and fails when there is a new one.
- [Data Transfer Object](patterns/data-transfer-object.md) (optional): Gives data from requests, files and other services a named type, after the program has checked it. Without that check the type is only a promise.
- [Adapter](patterns/adapter.md) (optional): Puts a small typed wrapper around a library that has no types, so that unchecked values do not spread through your code.

## Related pages
- [Adopt a language, framework or library, or write it yourself](adopt-a-framework-or-library.md)
- [Change a public API without breaking the programs that use it](change-a-public-api-without-breaking-clients.md)
- [Keep a growing HTTP API consistent](keep-an-api-consistent.md)
- [Get data in a fixed form from a language model, and trust only what was checked](get-reliable-structured-output-from-a-model.md)

## How it fits together
Our summary, not evidence.
1. Choose the tool and a few rules that find real bugs. Run it once and count errors by rule and by folder. Do not start with the strictest setting only because it exists.
2. Fix the version and the settings in the repository. The editor, the developer's machine and the build must give the same answer.
3. Decide about code you do not own. Leave out generated files and copied libraries, and fix the generator instead of its output. For a library without types, look for a type package, write a small description of the parts you use, or switch off the missing-types message for that one library.
4. Record today's errors. There are three common forms: a file with counts for each file and rule, a list of modules that are not strict yet, or a comment at each place. A count in a file is easy to create. Its weakness is that one fixed error can hide one new error of the same kind. A list of modules is weaker, because every new error in a listed module goes unseen. Keep that list by small modules, or switch off only the kinds of error that the module has.
5. Let the build fail on anything new, on a new entry in the list, and on an entry that is no longer needed. Without the last check, the space left by a fixed error can be filled again.
6. Require types or the new rule for new files at once. Also ask for a reason and a rule name in every comment that switches a rule off.
7. Work in an order that helps the rest: first shared helpers and data models that many files import, then modules that change often or cause incidents, then the edges where outside data enters. Leave quiet code for the end.
8. Take one rule or one folder at a time. Keep these changes small and separate from features.
9. Decide for each error if it is a wrong type, unreachable code or a real bug. A change for types should not change behaviour. If it does, such as a new default value or a new early return, put it in its own change with a test.
10. Let scripts do only repeated, mechanical edits, and review the script as well as a sample of its result. Types guessed by a tool describe what it saw, not what is allowed.
11. Check outside data while the program runs, such as requests, stored JSON and answers from partners. See validate-input-at-the-edges.
12. When a list is empty, delete it together with its special script and switch the rule on for everything. If the rest is not worth the work, write down that you stop, and keep the block on new errors.
13. Treat an update of the checker as its own change, because a new version can report new errors in old code. Record them in the same way.

## What must stay true
- **A change cannot add a new error of a kind that is already checked.** Without architecture-fitness-function in the build, people fix old errors while others add new ones, and the number never falls.
- **The list of accepted old errors only gets shorter, except in a reviewed change of the tool or the rules.** Without a check on the list itself, adding a line to it becomes the quickest way to a green build.
- **A type is a fact that the program has checked or created, not a wish.** Without a check before the data-transfer-object is made, the code says "number" and the partner sends text. The checker is silent and the program fails later.
- **Adding types does not change what users see.** Without small separate changes, a "harmless" default value for a missing field hides an error that used to be visible, and nobody finds the change that did it.
- **Everybody gets the same result from the same code.** Without a fixed version and shared settings, the build fails for errors that the developer cannot see.

## Tests worth having
- **New error in an old file:** Add one new violation to a file that already has accepted errors. Expect: The build fails and names the place. If it does not, your list hides whole modules. Also fix one old error in the same change, to see whether your tool notices the exchange.
- **Growing list:** Add a module to the list of exceptions, or raise a count by hand. Expect: The build or a reviewer stops it.
- **Fixed error:** Fix one accepted error and leave the list as it is. Expect: The build asks you to shorten the list.
- **Broken checker:** Give the tool an invalid configuration file, or an empty set of files. Expect: The build fails. It does not report "no errors".
- **Outside data of the wrong type:** Send text where the type says number, in a test that calls the real entry point. Expect: The program refuses it with a clear message, although the type checker had no complaint.
- **Generated files:** Generate the code again. Expect: No manual fix is lost and no new error appears.

## zulip/zulip
Zulip, a team chat server written in Python with Django. An ordinary large web application. License: Apache-2.0.

**Limits of this example:** Three strict options are still off in the settings we read, and 26 library names without types are accepted in a list (our count at the linked commit), so values from them are not checked. We found no check that stops somebody from adding a module to the list. The list became shorter over years, but we found no measurement of bugs avoided.

**Code and documents:**
- In release 1.8.0 the check for missing values is on for everybody, followed by modules where it is switched off. Our own count is 68 such entries here (April 2018) and 36 in release 2.0.0 (March 2019). https://github.com/zulip/zulip/blob/a6a5636a326d/mypy.ini#L4-L16
- Today the strict mode is on, with three named exceptions. https://github.com/zulip/zulip/blob/4351355c35c1/pyproject.toml#L404-L408
- The rule for types at the border to unchecked code. A value gets a type only after it was checked. https://github.com/zulip/zulip/blob/4351355c35c1/docs/testing/mypy.md#L245-L251
- Every comment that switches off an error must name the error and give a reason. https://github.com/zulip/zulip/blob/4351355c35c1/docs/testing/mypy.md#L365-L369

**What the authors wrote** (the part after the quote is our reading):
- 2017-01-24 (issue): "one that folks can chip away at over time, fixing one section at a time" The check for missing values gave about 600 errors, so the maintainer asked for many small steps. He expected it to catch bugs. https://github.com/zulip/zulip/issues/3447
- 2018-12-17 (issue, comment): "There's still a reasonable project of shrinking that exclude list" The issue was closed when the check was on by default with a list of exceptions. The rest was left for later. https://github.com/zulip/zulip/issues/3447#issuecomment-447722184
- 2021-04-13 (commit): "as well as several options that need to" Before using the single strict switch, they wrote out each of its options and which ones had to stay off for the moment. https://github.com/zulip/zulip/commit/51c1feb165a2

## getsentry/sentry
Sentry, an error tracking service with a very large Python codebase. License: FSL-1.1-Apache-2.0.

**Limits of this example:** The scripts around the lists are more than most teams need. The hook compares with the last local commit and looks only at its list. The last step was one very large change, and it kept wrong old behaviour behind casts and ignore comments on purpose. Returning an unchecked value is still allowed. We read the code and did not run it.

**Code and documents:**
- The start of the list of modules whose errors were ignored, in release 23.6.0. Our own count is 1,674 names here (June 2023) and 505 in release 24.1.0 (January 2024), where only 18 kinds of error were still switched off for them. https://github.com/getsentry/sentry/blob/d9d20137f236/pyproject.toml#L140-L146
- A hook compares the list with the last commit and fails when a module was added. https://github.com/getsentry/sentry/blob/16d9b182dbe5/tools/mypy_helpers/prevent_weaklist_additions.py#L58-L69
- Now strict mode is on for the whole codebase, with one of its options switched off. One library is still skipped further down. https://github.com/getsentry/sentry/blob/16d9b182dbe5/pyproject.toml#L372-L374
- The guide says that a change for types must keep the behaviour. https://github.com/getsentry/sentry/blob/16d9b182dbe5/docs/python-typing.md#L11

**What the authors wrote** (the part after the quote is our reading):
- 2026-05-04 (pull request, merged): "it would silently get lenient checking" At first strict modules were listed. A forgotten new file was then checked loosely. The change turned this around, so that new files are strict and old ones are listed. https://github.com/getsentry/sentry/pull/114719
- 2026-11-03 (pull request, merged): "The behavior fixes that were folded into #129447 come back as separate PRs stacked on this branch." The first large attempt, 129447, mixed types with behaviour fixes and was closed. This types-only version was merged. https://github.com/getsentry/sentry/pull/129614
- 2026-11-03 (pull request, merged): "so the two PRs raced and CI started reporting" A change without types was merged after the strict switch, and the main branch failed on the same day. Test again against the newest main branch before such a merge. https://github.com/getsentry/sentry/pull/129691

## grafana/grafana
Grafana, a dashboard platform. The example is about ESLint in its TypeScript frontend. License: AGPL-3.0-only.

**Limits of this example:** The file counts errors for each file and rule, so an exchange of one error for another is not visible in it. It still held entries for 602 files at the linked commit of 23 December 2026 (our own count). A comment in the settings says that the private enterprise code has no such file yet. We found no measurement of the time saved.

**Code and documents:**
- The accepted old errors, as a number for each file and rule. https://github.com/grafana/grafana/blob/afa73bbc3b76/eslint-suppressions.json#L1-L6
- The rule itself is a full error, although old places still break it. https://github.com/grafana/grafana/blob/afa73bbc3b76/eslint.config.js#L685-L693
- One command removes entries that are no longer needed. https://github.com/grafana/grafana/blob/afa73bbc3b76/package.json#L50

**What the authors wrote** (the part after the quote is our reading):
- 2025-06-02 (pull request, merged): "This also makes it easier to add new rules into the config and fix them over time" They replaced a separate tool (betterer) by the function built into ESLint. Two sets of settings had been easy to break and hard to understand. https://github.com/grafana/grafana/pull/106267
- 2025-09-02 (pull request, merged): "Simpler tooling for frontend development!" The old tool was removed completely after the move. https://github.com/grafana/grafana/pull/110469

## Lessons
- Make the strict setting the default and list the exceptions. Sentry first did it the other way round, and a new file that nobody listed was checked loosely.
- Keep behaviour fixes out of a change for types. Sentry closed a mixed change and merged a version with types only.
- Prefer what the tool has built in. Grafana removed an extra tool when ESLint could record old errors itself.
- Expect years, not weeks, for a large codebase. Zulip's list for one option was started in 2018 and still had entries in 2019.
- A clean type check says nothing about data from outside, wrong calculations, permissions or timing. Tests are still needed.

## What this does not show
['The projects show the lists, the hooks and the order of events. None of them measured how many bugs the checks prevented.', 'The counts of list entries are ours, made at the linked commits and releases. The projects do not publish them.', 'The advice about generated files, the order of work and the review of scripted edits is ours.']

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/add-types-or-strict-checks-gradually/
