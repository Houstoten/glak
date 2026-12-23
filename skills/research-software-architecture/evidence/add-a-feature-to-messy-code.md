# Add a feature to messy code, or split a huge file, without breaking it

Add behaviour to code that is hard to read, or divide a huge function, class or file, so that existing behaviour stays the same, each step can be reviewed, and other people's open work still merges.

## In short

**Usual way:** The usual way is to add the feature, clean up only the code it touches, and put any larger clean-up in a separate pull request. A study of Java projects supports the first part, because developers there restructured code mainly when requirements changed. How strictly teams separate the two is less certain. A planned split of a whole file is less common, and conflicts in the same file every week are a sign that you need one.

**Simpler option:** Write the new behaviour as a separate function with explicit inputs and a returned result, and test it alone. Call it from one place in the old code. Extract only the lines that the new call needs. Do not reorganise the rest in the same piece of work. This is often enough, and undoing it means removing one call.

**Too much when:** The feature fits in a new function with one call from the old code. Add it and leave the rest alone. The code is ugly but rarely changes and works. A split brings risk and review time, and no user benefits.

**Traps:**
- **Each change either moves code or changes behaviour, never both.** A changed condition is hidden among hundreds of moved lines. Reviewers miss it, and undoing the bug also undoes the move that other work now depends on.
- **Effects still happen in the same order, in the same transaction, and the same number of times.** An extracted step sends an email before the order is saved. The save fails, and the customer has a confirmation for an order that does not exist.
- **Every value that crosses the new border is visible as a parameter or a result, or has one documented owner.** Without dependency-injection or explicit parameters, two files keep changing the same global variable. A later edit in one file breaks the other, and nothing in the code shows the link.
- **Names used from outside keep working until their users have moved.** Without a facade or one complete update, a queued job, a plugin or a script still asks for the old path and fails after the deploy, although the build passed.

**Try first:** Compare removed and added lines of the move with a tool that detects moved lines, ignoring indentation and imports. Expect: Only imports, names of modules and function headers differ. Every other difference is explained or removed from this change.

**Sources:**
- Why We Refactor? Confessions of GitHub Contributors: "refactoring activity is mainly driven by changes in the requirements and much less by code smells" https://arxiv.org/abs/1607.02459
- Shopify, an online shop platform with a very large Ruby on Rails application, 2020: One class, Shop, had well over 3000 lines. The team did not split it by line count. It used a code metric to find the worst part, the store settings, and moved settings out in seven steps. The old and the new place were both written until the new one was trusted. https://shopify.engineering/refactoring-legacy-code-strangler-fig-pattern
- zulip/zulip: The project's rule. Tests for existing behaviour, renames and other preparation come first, in commits that can be merged without the feature. Moves are separate even from refactoring inside one file. https://github.com/zulip/zulip/blob/4351355c35c1/docs/contributing/commit-discipline.md#L39-L46
- postgres/postgres: The new file has a stated purpose and three main steps, which are prepare, replay and finish. https://github.com/postgres/postgres/blob/b1d94ec8bab2/src/backend/access/transam/xlogrecovery.c#L3-L14
- microsoft/TypeScript: One function holds the shared variables. The comment shows that the team chose the form of the code for speed. (TDZ checks are run-time checks that a variable was already set.) https://github.com/microsoft/TypeScript/blob/c9e7428bb76f/src/compiler/checker.ts#L1486-L1520

## Fits when
- A new feature needs a change in the middle of a long function, and nobody is sure what else that change affects.
- One file or class has grown so large that several people edit it at once, or unrelated changes break each other.
- The code will keep changing, so easier later changes will pay for the work.

## Too much when
- The feature fits in a new function with one call from the old code. Add it and leave the rest alone.
- The code is ugly but rarely changes and works. A split brings risk and review time, and no user benefits.
- The code will be deleted or replaced soon.
- The only reason is a line limit. Parts that share all their data are still one unit after the split.

## Simpler option
Write the new behaviour as a separate function with explicit inputs and a returned result, and test it alone. Call it from one place in the old code. Extract only the lines that the new call needs. Do not reorganise the rest in the same piece of work. This is often enough, and undoing it means removing one call.

## What most teams do
The usual way is to add the feature, clean up only the code it touches, and put any larger clean-up in a separate pull request. A study of Java projects supports the first part, because developers there restructured code mainly when requirements changed. How strictly teams separate the two is less certain. A planned split of a whole file is less common, and conflicts in the same file every week are a sign that you need one.

**The examples below:** All three examples are special because of their size. Zulip and PostgreSQL split files of about 9,000 lines or more, and TypeScript kept its file whole for speed; the habit of separate moves is the part that fits any team.
- Why We Refactor? Confessions of GitHub Contributors (study): "refactoring activity is mainly driven by changes in the requirements and much less by code smells" A 2016 study asked developers of Java projects on GitHub why they had just refactored; new requirements were the main reason. https://arxiv.org/abs/1607.02459
- Google Engineering Practices, small changes (guide): "best to do refactorings in a separate CL from feature changes or bug fixes" A public review guide of one large company asks for separate changes, but lets small clean-ups stay with the feature. https://google.github.io/eng-practices/review/developer/small-cls.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Shopify, an online shop platform with a very large Ruby on Rails application, 2020:** One class, Shop, had well over 3000 lines. The team did not split it by line count. It used a code metric to find the worst part, the store settings, and moved settings out in seven steps. The old and the new place were both written until the new one was trusted. "any steps taken were easily reversible in case we changed our minds about a modelling decision or made a mistake" **For you:** Take one subject out of the huge class and make each step easy to undo. The steps with a second table are needed only when the data moves too, not for a pure move of code. https://shopify.engineering/refactoring-legacy-code-strangler-fig-pattern
- **Dan Abramov, a well-known React developer, about his own work on a graphics editor, 2020:** He rewrote a colleague's repetitive code in one night without asking, and halved its size. His boss asked him to undo the change. Later the shapes needed many special cases, which stayed easy in the repetitive version. "My code traded the ability to change requirements for reduced duplication, and it was not a good trade." **For you:** Talk to the author first, and name the next change that the new structure makes easier. Repetition alone is not a reason to restructure. https://overreacted.io/goodbye-clean-code/

## Patterns in it
- [Facade](patterns/facade.md) (optional): Keeps the old public names in one place and forwards them to the new files. Needed when callers cannot all change together, such as plugins, other repositories or open branches.
- [Branch by Abstraction](patterns/branch-by-abstraction.md) (optional): Gives old and new code the same interface when a part must be rewritten and not only moved. Not needed for a pure move.
- [Feature Toggle](patterns/feature-toggle.md) (optional): Turns the new behaviour on separately from the deploy. Use it for the feature, not for moved code, because two copies of moved code soon differ.
- [Dependency Injection](patterns/dependency-injection.md) (optional): Passes the clock, database, sender or shared state into an extracted part, so its needs are visible and it can be tested alone.
- [Bounded Context](patterns/bounded-context.md) (optional): Helps to choose the parts by business subject and data ownership, instead of by technical type or line count.
- [Architecture Fitness Function](patterns/architecture-fitness-function.md) (optional): An automatic check that stops new import cycles, or stops new code from entering the old file while the split is unfinished.

## Related pages
- [Split a huge file, class or function](split-a-huge-file-or-function.md)
- [Upgrade a major framework version or replace a dead dependency](upgrade-a-framework-or-replace-a-dependency.md)
- [Break a circular dependency between modules or services](break-a-circular-dependency.md)
- [Decide which part of the code may use which other part](limit-what-parts-may-import.md)

## How it fits together
Our summary, not evidence.
1. Decide whether to touch the structure at all. Name the next change that it makes easier. If you cannot, add the feature with the simpler option.
2. Find what the code really does. List its inputs, returned values, writes, messages, logs that others read, errors, and the order of these effects. Check the history for the reason behind odd lines.
3. Add tests for the behaviour you will touch, as a separate change before the move. If nobody understands the code, use the page add-tests-to-code-nobody-understands.
4. Look for hidden shared state, which means global variables, fields set in one method and read in another, caches, open transactions and locks. Turn each into a parameter or a returned value where possible, one small change at a time.
5. Group the lines by the data they use and the effects they cause. A good part has few inputs, one clear result, and owns its data. Prefer to separate a calculation from the code that saves or sends its result.
6. If steps must change order to make the parts possible, do that in its own change and explain why the new order is safe.
7. Move the code in a change that does nothing else. No renames inside the body, no clean-up, no fixes. Use an editor or script for large moves, and let reviewers check the plan and the script as well as the result.
8. Search for the old path as text too. Test patches, job names in a queue, saved class names, configuration, build lists and documentation may contain it, and a type checker does not see these.
9. Keep the old public names if you do not control all callers, and say when they will go. If you control all callers, update them together and delete the old file.
10. Before a big move, ask who has open work in the file. Agree on a time, merge or finish that work first, and do the move quickly. Repeat it on maintained release branches if fixes must still be copied there.
11. Now add the feature in its own change. Release it separately, so a problem can be traced to one of them.
12. For a very large file, repeat one subject at a time, starting with parts that depend on nothing else in the file. New code goes to the new places from the first day. It is fine to stop when the painful part is out.

## What must stay true
- **Each change either moves code or changes behaviour, never both.** A changed condition is hidden among hundreds of moved lines. Reviewers miss it, and undoing the bug also undoes the move that other work now depends on.
- **Effects still happen in the same order, in the same transaction, and the same number of times.** An extracted step sends an email before the order is saved. The save fails, and the customer has a confirmation for an order that does not exist.
- **Every value that crosses the new border is visible as a parameter or a result, or has one documented owner.** Without dependency-injection or explicit parameters, two files keep changing the same global variable. A later edit in one file breaks the other, and nothing in the code shows the link.
- **Names used from outside keep working until their users have moved.** Without a facade or one complete update, a queued job, a plugin or a script still asks for the old path and fails after the deploy, although the build passed.
- **The software builds, starts and passes its tests after every step.** Work must stop halfway through, or a bug must be found by testing old versions one by one, and the steps in between do not run.
- **There is one copy of each rule after the move.** The old function stays "just in case". A later fix reaches only one copy, and two screens show different prices.

## Tests worth having
- **Move check:** Compare removed and added lines of the move with a tool that detects moved lines, ignoring indentation and imports. Expect: Only imports, names of modules and function headers differ. Every other difference is explained or removed from this change.
- **Failure in the middle:** Make each external call or save fail, one at a time, before and after the split. Expect: The same data is saved, the same messages are sent and the same error reaches the caller.
- **Two calls and a second call:** Run the code twice in one process, then run two calls at the same time with different customers. Expect: No value from one call appears in the other. This finds state that moved from a local variable to a shared one.
- **Old and new version together:** Put a job in the queue with the old version, deploy the new version, and let it process the job. Then do it in the other direction. Expect: Both versions find the job's code and data by name. If not, keep the old name for one more release.
- **Clean start:** Start each program, worker and command from an empty environment, not only the test suite. Expect: No import cycle or missing registration. Code that ran because a file was imported still runs.
- **Edge sizes:** Test empty, exactly full and partly full inputs at the new border between parts. Expect: The same result as before. A buffer or list that crosses the border now has a stated length.
- **Speed:** Measure the normal case and the busiest loop before and after. Expect: No important slowdown. If a hot path became slower, reconsider this split.

## zulip/zulip
Zulip, a team chat server written with Django. It split two central Python files, one with about 9,000 lines of business actions and one with the database models. License: Apache-2.0.

**Limits of this example:** The actions split was one pull request with 46 commits that touched 206 files. It was a coordinated move, not a slow one. Some new files are still large, and message_send.py is over 100 KB in the version we read. Some planned clean-up was left for later in the pull request. We read the code and did not run it. We found no measurement of fewer bugs or faster work after it.

**Code and documents:**
- The project's rule. Tests for existing behaviour, renames and other preparation come first, in commits that can be merged without the feature. Moves are separate even from refactoring inside one file. https://github.com/zulip/zulip/blob/4351355c35c1/docs/contributing/commit-discipline.md#L39-L46
- The advice for the usual case, when you find in the middle of a feature that the old code must change first. https://github.com/zulip/zulip/blob/4351355c35c1/docs/contributing/commit-discipline.md#L94-L98
- After the models split, the package still offers the model classes under the old import path. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/models/__init__.py#L1-L12
- A list of file paths written as text. An import tool does not see such a list, so it must be checked by hand after a split. https://github.com/zulip/zulip/blob/4351355c35c1/zerver/lib/test_fixtures.py#L26-L35

**What the authors wrote** (the part after the quote is our reading):
- 2022-04-12 (pull request, merged): "This was mostly generated by an automated splitting tool I wrote" The author turned a plan (function name and new file) into commits with a script, and fixed some places by hand. The old file was deleted at the end. https://github.com/zulip/zulip/pull/21770
- 2022-04-12 (pull request, merged): "Commit ordering needs to be adjusted to avoid further intermediate import cycles as well." The first plan created import cycles. The author changed the plan and the order of commits, so that steps in between also avoid cycles. The same list mentions text references to the old module, especially in tests. https://github.com/zulip/zulip/pull/21770
- 2022-04-15 (pull request, merged, comment): "make a backported version for the 5.x branch so that we can still backport changes that involve" The project lead asked for a copy of the split on the release branch, so that later fixes could still be copied there. This was done on the same day (commit 4d0ddf483da4). https://github.com/zulip/zulip/pull/21770#issuecomment-1099847161
- 2022-08-12 (commit): "Now that we've split this out from the enormous actions.py, it makes sense to include this in the set of inputs" A concrete gain four months later. The smaller file could be added to the list of files that trigger a rebuild of the test database. https://github.com/zulip/zulip/commit/5bd1a85659a3

## postgres/postgres
PostgreSQL, the database. The example is xlog.c, which handles the write-ahead log (the record of changes used after a crash), and its very long function StartupXLOG. License: PostgreSQL.

**Limits of this example:** This is low-level C code, not an ordinary application, but its messages explain the method well. The result is still large, with over 10,000 lines in xlog.c and over 5,000 in xlogrecovery.c in the version we read. The new file still has many file-level variables. Two of its splits introduced bugs that were fixed on the same or the next day. We read the code and did not run it.

**Code and documents:**
- The new file has a stated purpose and three main steps, which are prepare, replay and finish. https://github.com/postgres/postgres/blob/b1d94ec8bab2/src/backend/access/transam/xlogrecovery.c#L3-L14
- The finishing step returns one structure with what the caller needs. https://github.com/postgres/postgres/blob/b1d94ec8bab2/src/backend/access/transam/xlog.c#L6577-L6584
- Both files need the same value. The new file keeps a copy, and the comment says when the copy stops being current. https://github.com/postgres/postgres/blob/b1d94ec8bab2/src/backend/access/transam/xlogrecovery.c#L271-L289

**What the authors wrote** (the part after the quote is our reading):
- 2021-11-05 (commit): "history has shown that we don't always think clearly about which timeline ID it's supposed to contain" Months before the split, uses of a global variable outside the file were replaced by parameters, function calls or local variables. The reason was confusion about its value, not the file size. https://github.com/postgres/postgres/commit/e997a0c64286
- 2022-02-16 (commit): "the point of this commit is to make these ordering changes more explicit, while the next commit mechanically moves the source code to the new file" The change of order and the move are separate commits. The author also added temporary comments that show reviewers which blocks go where. https://github.com/postgres/postgres/commit/be1c00ab13a7
- 2022-02-16 (commit): "Fix read beyond buffer bug introduced by the split xlog.c patch." A careful split with three named reviewers still had a bug. The new function returned only the valid part of a block, but the caller still copied a full block. The new border had changed what the data meant. https://github.com/postgres/postgres/commit/9ed87a78e037
- 2012-10-02 (commit): "This is just refactoring, to make the functions accessible outside xlog.c." An earlier split was preparation for a feature that would come in a later patch. https://github.com/postgres/postgres/commit/d5497b95f3ca
- 2012-10-03 (commit): "Fix two bugs introduced in the xlog.c split." One day after that "just refactoring" commit, a developer noticed that a history file was no longer archived. A side effect had been lost. The other problem was a wrong comment. https://github.com/postgres/postgres/commit/bc1229c83238

## microsoft/TypeScript
The TypeScript compiler. For years its type checker stayed in one file and one enclosing function. This is the example that chose not to split. License: Apache-2.0.

**Limits of this example:** This is a compiler with extreme speed needs, so its reason does not apply to most applications. The main reason was given by team members in issue comments. The measurement there is for one experiment that turned variables into fields of a class. It did not test a split into files. The JavaScript version was later replaced by a version in Go, where the checker is spread over several files. The largest still has over 33,000 lines. We did not find a statement that the file layout was a goal of the new version.

**Code and documents:**
- One function holds the shared variables. The comment shows that the team chose the form of the code for speed. (TDZ checks are run-time checks that a variable was already set.) https://github.com/microsoft/TypeScript/blob/c9e7428bb76f/src/compiler/checker.ts#L1486-L1520
- In the Go version, a method of the shared Checker type sits in a separate file for comparing types. The files are separate, but the state is still shared. https://github.com/microsoft/TypeScript/blob/89f33179f436/tsc/internal/checker/relater.go#L118-L120

**What the authors wrote** (the part after the quote is our reading):
- 2017-08-22 (issue, comment): "it looks like there is a large increase in check time" A contributor had moved the shared variables into a class with a tool, as a first step to a split, and reported that the normal tests passed. The team's own performance run then showed 17 and 24 percent more checking time on one project, in two different runtimes. https://github.com/microsoft/TypeScript/issues/17861#issuecomment-324069296
- 2021-01-26 (issue, comment): "It is a fact in modern JS engines that bare-name lookups like" A maintainer explains the reason. Hundreds of functions share hundreds of plain variables, and reading these is much faster than reading fields of an object. A split into files would need such an object. https://github.com/microsoft/TypeScript/issues/17861#issuecomment-767718112
- 2020-10-06 (issue, comment): "The main reason we haven't done this is performance" The answer of a team member to a new request to split the file, which then had over 40,000 lines. He added that splitting does not reduce the amount or difficulty of the code, but that some parts would be better in their own module. https://github.com/microsoft/TypeScript/issues/40937#issuecomment-704508234
- 2019-08-03 (pull request, merged): "This PR moves the various const enums" Small parts did leave the big function when there was a reason. These values never change, and creating them again on every call was unnecessary work. https://github.com/microsoft/TypeScript/pull/32691

## Lessons
- Remove shared state first, then change the order, then move. PostgreSQL did these as separate commits, and its move was easier to describe because of it.
- Do not call a move safe because it is "just refactoring". Both PostgreSQL splits shown here needed a bug fix within a day. One lost a side effect and one changed the meaning of data at the new border.
- Choose between two honest ways to handle names. Zulip updated all callers and deleted the old actions file, but kept the old import path for its model classes. Use the second way when you do not control the callers.
- Move a very large file quickly when everybody works in it. A script lets you repeat the move on the newest code, which a manual move of 200 files does not.
- Remember release branches. Zulip copied its split to the maintained branch, so later fixes could still be copied.
- Judge review size by effort. Google's review guide calls about 100 lines usually reasonable and 1,000 usually too large, but allows large changes made by a trusted tool (https://github.com/google/eng-practices/blob/3bb3ec25b3b0/review/developer/small-cls.md).
- A split does not make code simpler by itself. If the parts still share all their state, you have the same problem in more files.
- Leaving a large file alone can be right when a measurement shows a real cost, as for TypeScript. Write the reason in the file, because people will ask again.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/add-a-feature-to-messy-code/
