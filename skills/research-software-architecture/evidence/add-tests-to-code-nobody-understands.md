# Add tests to code that nobody understands before changing it

Record what unknown code does today, including its odd behaviour, so that a later change shows every difference and a person can decide whether each difference is wanted.

## In short

**Usual way:** Most teams do not first cover old code with tests. They add a few tests around the part that they are about to change, and check the rest by hand. This is our judgement, supported by the advice in Django's tutorial. You need the fuller method when a wrong result costs money or data, or when nobody can say what the correct result is.

**Simpler option:** Take 10 to 20 varied inputs. Use a test database and block emails, payments and other outside calls first, because unknown code may do real work. Run the old code, save the results to files, make the change, run it again and compare. Explain each difference, then throw the files away. This is enough for one short change by one person. Keep permanent tests only if the code will change again or several people work on it.

**Too much when:** The code will be deleted without a replacement, or its behaviour will be replaced on purpose. Write tests for the wanted behaviour. Existing tests already fail when you break the part that you will change. Try it before you add more.

**Traps:**
- **The recorded tests pass on the old code before anything changes, every time and on every machine.** Without a fixed clock or random source (for example through dependency-injection), a test fails at midnight or on another machine. People run it again until it passes, and later ignore a real failure.
- **The logic under study runs for real, and only the outside is replaced.** Without a clean cut at an adapter, the test replaces the function that is wrong. The test passes and customers are charged twice.
- **Recorded behaviour is described as present behaviour, not as correct behaviour.** A later developer finds a test for a bug, thinks that it is a requirement, and puts the bug back after somebody fixed it.
- **Expected results never change without a person who understands the difference.** One command updates 300 files, nobody reads them, and a wrong total becomes the new expected total.

**Try first:** Skip a save, swap two effects, change a limit by one, ignore an input, and return a fixed answer, one at a time. Expect: At least one test fails for each. The message shows what changed.

**Sources:**
- Django tutorial, part 5, on automated testing: "fruitful to write your first test the next time you make a change, either when you add a new feature or fix a bug" https://docs.djangoproject.com/en/5.2/intro/tutorial05/
- GitHub, a code hosting service, 2015: GitHub replaced the code that creates merge commits. It ran old and new code on real requests, first on 1% of them, and gave users only the old result. After 4 days of fixing differences, a full day at 100% showed none. Some differences were bugs in the old code. https://github.blog/engineering/infrastructure/move-fast/
- edx/enterprise-subsidy: The file says that it describes present behaviour. It replaces only outside services and lists what every test must check. https://github.com/edx/enterprise-subsidy/blob/52b68cb8ce6b/enterprise_subsidy/apps/subsidy/tests/test_redemption_characterization.py#L4-L15
- getsentry/sentry: The full path through the database is slow and the short path is less realistic. The team uses the full path for the current rules and the short one for older rules. https://github.com/getsentry/sentry/blob/6a0289f7a595/tests/sentry/grouping/__init__.py#L213-L225
- astral-sh/ruff: Both versions run on the same copy of a project with the same options, and the two outputs are compared. A crash line in the new output raises an error. https://github.com/astral-sh/ruff/blob/c43b2afd786a/python/ruff-ecosystem/ruff_ecosystem/check.py#L511-L543

## Fits when
- The code matters, has few tests, and must be changed or moved.
- Nobody can say which behaviour is intended, but users or other systems may depend on it.
- The same input can be run again, or its outside calls can be replaced by recorded answers.

## Too much when
- The code will be deleted without a replacement, or its behaviour will be replaced on purpose. Write tests for the wanted behaviour.
- Existing tests already fail when you break the part that you will change. Try it before you add more.
- The change is a new function beside the old code. Test the new function and its one call.

## Simpler option
Take 10 to 20 varied inputs. Use a test database and block emails, payments and other outside calls first, because unknown code may do real work. Run the old code, save the results to files, make the change, run it again and compare. Explain each difference, then throw the files away. This is enough for one short change by one person. Keep permanent tests only if the code will change again or several people work on it.

## What most teams do
Most teams do not first cover old code with tests. They add a few tests around the part that they are about to change, and check the rest by hand. This is our judgement, supported by the advice in Django's tutorial. You need the fuller method when a wrong result costs money or data, or when nobody can say what the correct result is.

**The examples below:** The edX example is closest to normal work, because it added tests just before a planned change. Sentry's large set of stored results and Ruff's comparison on many public projects are special to products that process very varied input.
- Django tutorial, part 5, on automated testing (official docs): "fruitful to write your first test the next time you make a change, either when you add a new feature or fix a bug" A widely used framework advises projects without tests to start at the next change, not with a separate testing project. https://docs.djangoproject.com/en/5.2/intro/tutorial05/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **GitHub, a code hosting service, 2015:** GitHub replaced the code that creates merge commits. It ran old and new code on real requests, first on 1% of them, and gave users only the old result. After 4 days of fixing differences, a full day at 100% showed none. Some differences were bugs in the old code. "we’ve fixed 2 serious merge-related bugs in the original Git implementation which had gone undetected for years" **For you:** When you cannot list all cases, real requests find them. A difference does not mean that the new code is wrong, so a person must judge each one. https://github.blog/engineering/infrastructure/move-fast/
- **Khan Academy, a non-profit learning site with a 10-year-old Python application, 2020:** While moving the backend to Go, the team called old and new code for the same field, logged differences and returned the old result. Some differences were only the random order of a Python set. Changes to data could not be compared this way, so they went to a small share of users first. "Our side-by-side tests don’t cover mutations. We had considered some approaches to allow this, but they were more complicated than we thought worthwhile." **For you:** Comparing live results works for code that only reads. For code that saves or sends something, record its effects in a test environment, or release it to a few users first. https://blog.khanacademy.org/incremental-rewrites-with-graphql/

Not found: Two reports about comparing old and new code. We searched for a company that wrote tests with saved results for unknown code and told how it ended, and found only tutorials.

## Patterns in it
- [Dependency Injection](patterns/dependency-injection.md) (optional): Lets a test pass in a fixed clock, fixed random values and a fake sender. This often needs one small, careful change in the old code first.
- [Adapter](patterns/adapter.md) (optional): Puts one thin layer around an outside service, so the test replaces that layer and not the logic you want to record.
- [Parallel Run](patterns/parallel-run.md) (optional): Compares old and new code on real requests when stored inputs are not varied enough. The user still gets the old result. Actions such as payments or emails must not run twice.
- [Branch by Abstraction](patterns/branch-by-abstraction.md) (optional): Keeps old and new versions callable through the same interface, so one set of tests can check both.

## Related pages
- [Add a feature to messy code, or split a huge file, without breaking it](add-a-feature-to-messy-code.md)
- [Test code that needs a database or an outside service](test-code-that-needs-a-database-or-service.md)
- [Adopt a language, framework or library, or write it yourself](adopt-a-framework-or-library.md)
- [Replace a legacy module without a big-bang switch](replace-a-legacy-module-gradually.md)

## How it fits together
Our summary, not evidence.
1. Limit the area. Start with the behaviour near the planned change, not the whole system. Pick an entry point that will still exist afterwards, such as a request, a command or a public function.
2. Find where the code touches the outside, such as network, database, files, clock, random values, environment settings and global state. Cut there. Do not replace functions inside the logic, because a later change can avoid the replacement and the test then proves nothing.
3. If no cut is possible, run the whole program from outside against a test database, or make one tiny change that passes the dependency in. Review that change with extra care, because no test protects it yet.
4. Choose inputs from real use. Look at logs and stored data for common cases, rare types, empty and very large values, old formats, errors and repeated requests. Add the branches that the code itself shows.
5. Keep the shape of real data but replace names, emails, free text, identifiers, file paths and secrets before the data enters the repository. Removing them later does not remove them from its history. Check a sample by hand.
6. Fix everything that changes between runs. Set the clock, time zone, language settings and random seed, and sort results that have no promised order. Replace the remaining changing values by fixed marks, but only those fields.
7. Record returned values, saved data, messages, outside calls and their order, and errors. A result alone can be right while a second payment is sent.
8. Record odd behaviour as it is. Mark it as odd in the test name or a comment, open a ticket, and fix it later in a separate change that also changes the test. Do not record a serious or dangerous bug as wanted behaviour. Tell the owner now.
9. Prove that the tests can fail. Break the code on purpose in several ways, one at a time. If no test fails, add an input or a check.
10. Merge the tests before the change, with the old code untouched. The change must then pass without edits to the tests, or each edited expectation must be explained.
11. For risky code, also compare old and new on many more inputs, or on real requests with parallel-run. Study every kind of difference.
12. Afterwards, replace the recordings that people need with small tests that state a rule. Delete comparison code, unused recordings and duplicate tests. Put an owner and a date on this work when you start.

## What must stay true
- **The recorded tests pass on the old code before anything changes, every time and on every machine.** Without a fixed clock or random source (for example through dependency-injection), a test fails at midnight or on another machine. People run it again until it passes, and later ignore a real failure.
- **The logic under study runs for real, and only the outside is replaced.** Without a clean cut at an adapter, the test replaces the function that is wrong. The test passes and customers are charged twice.
- **Recorded behaviour is described as present behaviour, not as correct behaviour.** A later developer finds a test for a bug, thinks that it is a requirement, and puts the bug back after somebody fixed it.
- **Expected results never change without a person who understands the difference.** One command updates 300 files, nobody reads them, and a wrong total becomes the new expected total.
- **No personal data or secret from real use is stored in the test files.** Every person and tool with access to the repository can read a customer's data, and an old copy survives a later deletion.

## Tests worth having
- **Broken on purpose:** Skip a save, swap two effects, change a limit by one, ignore an input, and return a fixed answer, one at a time. Expect: At least one test fails for each. The message shows what changed.
- **Run again and in another order:** Run the tests 20 times, in random order, in parallel, with another time zone and another date. Expect: The same result each time.
- **Outside call fails:** Make each replaced service time out, refuse, and fail after it already did the work. Expect: The present state, messages and error are recorded for each case, also when the behaviour is odd.
- **Recording is missing:** Delete one expected file and run the tests as the build server does. Expect: The test fails. It must not create a new expected file and pass.
- **Request changes:** Change the content sent to a replaced service, but keep the address and the answer the same. Expect: The test fails. Otherwise the replacement checks too little.
- **Old and new differ in a known way:** Add one deliberate difference to the new version and run the comparison. Expect: The comparison reports it. A crash or an empty result on either side is also reported, never counted as equal.
- **Personal data:** Search inputs, recordings and failure output for emails, phone numbers, tokens and real user names. Expect: Only invented values.

## edx/enterprise-subsidy
A Django service of the edX learning platform that pays for course enrolments from a company's budget. It added tests for its payment steps before a planned refactoring. License: AGPL-3.0.

**Limits of this example:** The tests are recent, so we cannot show how well they protected the finished refactoring. One group simulates a failed save by replacing the save method of a library model, which depends on inner details. The pull request text contains results that we did not repeat. We read the code and did not run it.

**Code and documents:**
- The file says that it describes present behaviour. It replaces only outside services and lists what every test must check. https://github.com/edx/enterprise-subsidy/blob/52b68cb8ce6b/enterprise_subsidy/apps/subsidy/tests/test_redemption_characterization.py#L4-L15
- Each outside call is recorded in order, together with the saved state at that moment. This records side effects as well as results. https://github.com/edx/enterprise-subsidy/blob/52b68cb8ce6b/enterprise_subsidy/apps/subsidy/tests/mixins.py#L99-L109
- An odd case is written down as it is. After a late error the learner keeps the course and the budget is not charged. https://github.com/edx/enterprise-subsidy/blob/52b68cb8ce6b/enterprise_subsidy/apps/subsidy/tests/test_redemption_characterization.py#L228-L236

**What the authors wrote** (the part after the quote is our reading):
- 2026-12-01 (pull request, merged): "Each break failed at least one test." The author broke the code in eight ways to check that the tests notice. No production code changed in this pull request. https://github.com/edx/enterprise-subsidy/pull/102
- 2026-12-01 (commit): "every test still passed, yet enterprise-access's redeem after a reversal" Review found a gap in the new tests. A refactoring could have ignored the caller's key for repeated requests, and all tests would have passed. The authors added a check of that key. https://github.com/edx/enterprise-subsidy/commit/b0c929368c02
- 2026-12-14 (pull request, merged): "Redemption characterization tests (ENT-12411): 23 passed, unchanged" A known bug, a free second enrolment after a refund, had been left out of the recorded tests and described in the first pull request. It was fixed separately, with its own tests, while the recorded tests stayed the same. https://github.com/edx/enterprise-subsidy/pull/114

## getsentry/sentry
Sentry, an error tracking application. The example is the code that decides which error reports belong together. Its tests run stored sample reports and compare the full explanation with saved text files, called snapshots. License: FSL-1.1-Apache-2.0.

**Limits of this example:** These are permanent tests of code that the team knows, not a one-time safety net. There were 199 files in the input folder, and each input is run for each supported rule set, so one change can alter many files. A developer can overwrite expected files with one setting. We found no measurement of how carefully such changes are reviewed. We read the code and did not run it.

**Code and documents:**
- The full path through the database is slow and the short path is less realistic. The team uses the full path for the current rules and the short one for older rules. https://github.com/getsentry/sentry/blob/6a0289f7a595/tests/sentry/grouping/__init__.py#L213-L225
- Direct checks stand beside the saved text. An error that the code catches and only logs would otherwise be easy to miss. https://github.com/getsentry/sentry/blob/6a0289f7a595/tests/sentry/grouping/test_variants.py#L23-L38
- A missing file counts as empty text. In normal mode a difference is reported, and expected files are written only when a setting asks for it. https://github.com/getsentry/sentry/blob/6a0289f7a595/src/sentry/testutils/pytest/fixtures.py#L298-L323
- A temporary test with a date in a comment is still there in December 2026. A comment alone did not get it removed. https://github.com/getsentry/sentry/blob/6a0289f7a595/tests/sentry/grouping/test_variants.py#L41-L43

**What the authors wrote** (the part after the quote is our reading):
- 2024-10-16 (pull request, merged): "Unfortunately, the corresponding snapshots are currently incorrect" The test setup had left out one processing step. The saved results were wrong, so passing tests confirmed the wrong output. https://github.com/getsentry/sentry/pull/79188
- 2024-10-22 (commit): "This bug was only even possible because we cherry-pick parts of the save pipeline to run" The authors then used the real path for the current rules, although it is slower. They kept the fast path for older rules. https://github.com/getsentry/sentry/commit/8e0058059ae1
- 2026-02-05 (commit): "all in-app function names, code lines, and filepaths have been changed, as has the error message" The first Windows sample was adapted from another operating system. Later the team used the structure of a real customer event and replaced the customer's own content. https://github.com/getsentry/sentry/commit/a3e9d5d22229
- 2023-01-09 (commit): "strips the milisecond precision, which makes for more stable snapshots" Small time differences had made other saved results unstable. The test now uses a less exact time. https://github.com/getsentry/sentry/commit/664e9c80f6ec
- 2026-10-28 (pull request, merged): "so that its diff can reflect only the snapshot changes actually caused by its code changes" New sample inputs were merged separately from the code change. Reviewers can then see which results the code itself changed. https://github.com/getsentry/sentry/pull/129052
- 2024-11-14 (commit): "They haven't been updated at all for the last two months and so aren't useful." A different group of saved results needed manual work every month. Nobody did it, and the team removed those tests. https://github.com/getsentry/sentry/commit/273097124afb

## astral-sh/ruff
Ruff, a tool that checks and formats Python code. Besides normal tests, it runs the old and the new program on many real public projects and shows the differences. This is the example that chose differently. License: MIT.

**Limits of this example:** No expected result is stored for this check, so it shows a change but not which side is right. Most of its projects follow a moving branch, so a later run may use different input. Both programs still read the same copy in one run. It works because the input is public code and the tool has no outside effects. Business data and payments need more care. We read the code and did not run it.

**Code and documents:**
- Both versions run on the same copy of a project with the same options, and the two outputs are compared. A crash line in the new output raises an error. https://github.com/astral-sh/ruff/blob/c43b2afd786a/python/ruff-ecosystem/ruff_ecosystem/check.py#L511-L543
- Summary lines are removed and the rest is sorted before the comparison. This removes noise, but it also means that a change of order is not reported. https://github.com/astral-sh/ruff/blob/c43b2afd786a/python/ruff-ecosystem/ruff_ecosystem/check.py#L570-L576
- Contributors are asked to explain the differences, and to turn useful ones into normal tests. https://github.com/astral-sh/ruff/blob/c43b2afd786a/CONTRIBUTING.md#L451-L458

**What the authors wrote** (the part after the quote is our reading):
- 2023-09-08 (issue): "we need additional tooling to avoid shipping unintentional changes" The issue asks to look at the whole ecosystem and not only a selected set of test cases. https://github.com/astral-sh/ruff/issues/7239
- 2023-10-25 (pull request, merged): "We are encountering a hard limit with the maximum comment length supported by GitHub." Differences from many projects became too long to show in one comment. The change shortened part of the report, and the author planned to move most of it elsewhere. https://github.com/astral-sh/ruff/pull/8223
- 2026-02-26 (pull request, merged): "obviously been a red flag, but I think it would be nice if CI failed when new" The report for an earlier change had shown a huge number of differences. The author calls this a warning sign that should have been noticed. The team made new crashes stop the build. A report that only informs is easy to overlook. https://github.com/astral-sh/ruff/pull/23597

## Lessons
- Test the tests. The edX authors broke the code in eight ways, and review still found a gap. Coverage only says that a line ran. It does not say that any test checks the result.
- Put the cut at the outside border. When Sentry's tests ran a chosen part of the real path, they missed a step and saved wrong results.
- Real shape and invented content work well together. Sentry replaced a guessed sample with the structure of a real event and changed the customer's own content.
- Separate three kinds of change, which are new inputs, new code, and accepted new results. Each is then easy to review.
- Keep saved results small. Save the fields that matter, one case per file, and add direct checks for facts that must always hold, such as "charged once". If nobody reads a difference, the file protects nothing.
- Comparing old and new needs no saved results and handles many inputs, but someone must judge each difference. Make crashes, missing results and very large differences stop the build.
- Plan the end. A date in a comment did not remove a temporary test at Sentry. Put the removal in the same ticket as the change.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/add-tests-to-code-nobody-understands/
