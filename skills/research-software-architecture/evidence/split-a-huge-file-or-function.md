# Split a huge file, class or function

Turn a file, class or function of hundreds or thousands of lines into parts that people can find, read and change alone, without changing what the program does, losing the history or blocking the work of others.

## In short

**Usual way:** Most guides ask for small functions and files, but the numbers differ a lot, and tools let you change or switch off the limit. In our judgement most teams split a little when they change the code anyway, and start a separate project only when a file blocks several people. The common sign is repeated merge conflicts or bugs in the same file.

**Simpler option:** Do not plan a big split. When you change the code for another reason, first take out the one part that you need, as a function or file with clear inputs, in its own commit, after you checked that a test covers its behaviour. Put new code outside the big file. This is enough for most code. Plan a full split when several people need the file every week, or the next features touch most of it. To add one feature, see the page add-a-feature-to-messy-code.

**Too much when:** The file is long but holds many small, separate pieces, much documentation, a table of data or generated code. Search works well there. The code rarely changes, or will soon be deleted or replaced.

**Traps:**
- **Every step does the same as before for each input, including errors and the order of effects.** A check is moved behind a save during the split. Forbidden changes are saved and only then refused.
- **Moving and changing are in different commits.** One changed condition is hidden among a thousand moved lines, and no reviewer sees it.
- **Names used by other code still work, or all their users change in the same step.** Without a facade, a plugin, a queued job or a template still asks for the old name and fails after the release.
- **State shared by the new parts is small, named and has one owner.** Local variables of a long function become fields that every method reads and writes. A field can also take a name that a framework already uses. This caused a wrong response type in Wagtail.

**Try first:** Compare removed and added lines with "git diff --color-moved" or a similar tool, ignoring spaces. Expect: Only imports, headers and names of files differ.

**Sources:**
- ESLint documentation, rule max-lines: "While there is not an objective maximum number of lines considered acceptable in a file, most people would agree it should not be in the thousands." https://eslint.org/docs/latest/rules/max-lines
- Shopify, a platform for online shops, 2020: They did not split the class at once. A code measuring tool pointed to the store settings as the worst part. The article shows how one setting, with its database column, moved to a new class in seven steps planned to be easy to undo. The article gives no measurement of the benefit. https://shopify.engineering/refactoring-legacy-code-strangler-fig-pattern
- wagtail/wagtail: The old import path stays the public door, and the comment says in which direction the new files may depend on each other. https://github.com/wagtail/wagtail/blob/b111717c4dcc/wagtail/models/__init__.py#L1-L10
- go-gitea/gitea: The former collection of leftovers now mostly calls start functions from other files. A comment states what is still open. https://github.com/go-gitea/gitea/blob/6dc95c384f00/web_src/js/features/repo-legacy.ts#L40-L74
- rust-lang/rust: The check and the comment that switches it off for one file. https://github.com/rust-lang/rust/blob/9431e4e320de/src/tools/tidy/src/style.rs#L692-L701

## Fits when
- People often change this code, and they search long, meet merge conflicts or break something that seemed unrelated.
- One function mixes several actions, and nobody can say which lines run for which action.
- A new feature will make an already large file grow again.

## Too much when
- The file is long but holds many small, separate pieces, much documentation, a table of data or generated code. Search works well there.
- The code rarely changes, or will soon be deleted or replaced.
- The only reason is a line limit. Pieces that still share all their variables are harder to follow in five files than in one.

## Simpler option
Do not plan a big split. When you change the code for another reason, first take out the one part that you need, as a function or file with clear inputs, in its own commit, after you checked that a test covers its behaviour. Put new code outside the big file. This is enough for most code. Plan a full split when several people need the file every week, or the next features touch most of it. To add one feature, see the page add-a-feature-to-messy-code.

## What most teams do
Most guides ask for small functions and files, but the numbers differ a lot, and tools let you change or switch off the limit. In our judgement most teams split a little when they change the code anyway, and start a separate project only when a file blocks several people. The common sign is repeated merge conflicts or bugs in the same file.

**The examples below:** Wagtail and Gitea are ordinary applications that split by subject and kept behaviour the same. The Rust project is special because of its size, its fixed limit and its speed needs.
- ESLint documentation, rule max-lines (official docs): "While there is not an objective maximum number of lines considered acceptable in a file, most people would agree it should not be in the thousands." A widely used JavaScript checker gives a rough limit and says that no exact number exists. https://eslint.org/docs/latest/rules/max-lines
- Google Python Style Guide, function length (guide): "If a function exceeds about 40 lines, think about whether it can be broken up without harming the structure of the program." A public guide used beyond Google treats the length as a reason to think and not as a rule. https://google.github.io/styleguide/pyguide.html
- Django documentation, organizing models in a package (official docs): "If you have many models, organizing them in separate files may be useful." The framework starts with one file and suggests a split when it grows, with the old import path kept in the package. https://docs.djangoproject.com/en/5.2/topics/db/models/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Shopify, a platform for online shops, 2020:** They did not split the class at once. A code measuring tool pointed to the store settings as the worst part. The article shows how one setting, with its database column, moved to a new class in seven steps planned to be easy to undo. The article gives no measurement of the benefit. "Shop is a hefty class with well over 3000 lines of code, and its responsibilities are numerous." **For you:** Take out one subject at a time and keep each step reversible. The seven steps with a new table are needed only when stored data moves too. For code alone, a move with the old name kept is enough. https://shopify.engineering/refactoring-legacy-code-strangler-fig-pattern
- **Brenden Cambier of madewithlove, a software consultancy, about his own small energy application, 2026:** A coding agent had put everything into one file of 5,000 lines. He gave it his coding rules and asked it to split the file. After about ten rounds the file had 500 lines and the tests passed. A second agent still refused the result, because the new classes used the old one's shared state and private methods. "The logic had been distributed across files, but authority remained concentrated in the same place." **For you:** Fewer lines do not prove a good split. Decide first which part owns which data, and check that the new parts do not call back into the old one. An agent will not decide this for you. https://madewithlove.com/blog/three-codexes-walk-into-a-codebase-the-fellowship-of-the-god-class/
- **John Carmack, game programmer at id Software, who also wrote control code for rockets, 2014:** He did the opposite of a split. He put all the small functions of the rocket control loop back into one long function. He found variables that were set several times, and the code got smaller. The email is from 2007. In 2014 he added that pure functions solve the real problem, hidden changes of state, more completely. "if a lot of operations are supposed to happen in a sequential fashion, their code should follow sequentially" **For you:** Do not split a long function only because it is long. If its steps run once, in order, and change shared state, keep them together and take out only the parts that calculate a result. His cases are games and control loops, not web applications. http://number-none.com/blow/blog/programming/2014/09/26/carmack-on-inlined-code.html

Not found: A company that split one huge file in a product with many users and measured the result.

## Patterns in it
- [Facade](patterns/facade.md) (optional): Keeps the old file or class as the public door that passes names or calls to the new parts, so callers do not change at once.
- [Command](patterns/command.md) (optional): Turns one very long function into a small class for one action. Local variables become fields, and the steps can then become methods. This can be a useful middle step.
- [Dependency Injection](patterns/dependency-injection.md) (optional): Passes the database, clock or other services into a separated part, so it can be tested without the rest.
- [Component-Based Architecture](patterns/component-based-architecture.md) (optional): For screens, gives each visible part its own file, state and inputs.
- [Architecture Fitness Function](patterns/architecture-fitness-function.md) (optional): A check that stops new circles between the parts, or stops the old file from growing. A line limit alone cannot judge whether a split helps.

## Related pages
- [Add a feature to messy code, or split a huge file, without breaking it](add-a-feature-to-messy-code.md)
- [Decide which part of the code may use which other part](limit-what-parts-may-import.md)
- [Choose how to organise the code of a game](structure-a-game.md)
- [Choose a mix of unit, integration and end-to-end tests, and keep it stable and fast](choose-a-mix-of-tests.md)

## How it fits together
Our summary, not evidence.
1. Decide with evidence. Look at how often the file changed in the last year and by how many people. Large and often changed comes first. Large and quiet can stay.
2. Before the first move, make sure that tests cover the behaviour near the cut, also refused input and errors. Without them, do not start. If nobody understands the code, use the page add-tests-to-code-nobody-understands first.
3. Choose the cuts by reason to change and by data. Lines that use the same variables stay together. Good names are a test. If the only name is "part 2" or "helpers", the cut is wrong.
4. For a file, start with parts that use nothing else in it, such as constants, types and pure functions. Then move whole subjects. Leave the tangled centre for last, and accept that it may stay.
5. For a class, group the methods by the fields they use. A group with its own fields is a separate class. Methods that use no field are functions.
6. For a function, first bring together the lines of each case, with small reorder commits. Move a line only if nothing between the old and new place depends on it or has an effect. Next separate reading and checking the input from doing the work. Then take out one action at a time, with inputs as parameters and one returned result.
7. Look at what the new parts share before you continue. If a part needs more than a few values, the cut is probably in the wrong place, or these values belong together in one object.
8. Keep order, transactions, locks and error handling where they are. If one must move, do it in a separate change with its own explanation.
9. Move code without editing it, one subject in each commit. Do not rename or clean up in the same commit.
10. Tell others before you start. Merge the open work that touches the file, or agree who will repeat it. Finish each move within days, because every later change to the old file is a conflict.
11. Protect the history. Make a pure rename its own commit, and do not squash it together with the edits. Show people "git blame -C", which follows moved lines. If your repository always joins the commits of a pull request, use a separate pull request for each move. List big mechanical commits in a file for "git blame --ignore-revs-file".
12. Check tests that replace a function by its text path. After a move, replacing the old name may no longer reach the moved code, and the test calls the real service.
13. After each part, build, start every program and run the tests. You can stop after any part. Check that the new parts do not reach into the old one's fields or private methods. If they do, you have more files but the same tangle.
14. Look again some weeks later. Files called legacy, common or utils are where the unfinished part collects.

## What must stay true
- **Every step does the same as before for each input, including errors and the order of effects.** A check is moved behind a save during the split. Forbidden changes are saved and only then refused.
- **Moving and changing are in different commits.** One changed condition is hidden among a thousand moved lines, and no reviewer sees it.
- **Names used by other code still work, or all their users change in the same step.** Without a facade, a plugin, a queued job or a template still asks for the old name and fails after the release.
- **State shared by the new parts is small, named and has one owner.** Local variables of a long function become fields that every method reads and writes. A field can also take a name that a framework already uses. This caused a wrong response type in Wagtail.
- **The software works after each merged part.** The split is a branch that lives for weeks. It meets conflicts every day and is given up.

## Tests worth having
- **Compare the lines:** Compare removed and added lines with "git diff --color-moved" or a similar tool, ignoring spaces. Expect: Only imports, headers and names of files differ.
- **Each action:** Run every case of the old function with valid input, refused input and a failing save, before and after the split. Expect: The same response with its status and headers, the same saved data and the same messages.
- **Two requests:** Use the new class or module for two different users in the same process, one after the other and at the same time. Expect: Nothing from the first appears in the second.
- **Old names:** Import every old public name, load an example plugin, and process a job that was queued by the old version. Expect: All work, or fail with a message that gives the new name.
- **Speed:** Measure start-up and the most used path before and after. Expect: No important change. Some compilers optimise differently after code moves between files.

## wagtail/wagtail
Wagtail, a content management system built on Django. It split a file of 1,856 lines with page screens, then the long function inside it, and later its models file of about 5,000 lines. License: BSD-3-Clause.

**Limits of this example:** The parts are easier to find but not all small. The editing screen has about 1,200 lines and the page models about 3,000 in the version we read. Methods still share data through fields of the screen class. Some circles between model files were avoided with imports inside methods. We read the code and did not run it. We found no measurement of the benefit.

**Code and documents:**
- The old import path stays the public door, and the comment says in which direction the new files may depend on each other. https://github.com/wagtail/wagtail/blob/b111717c4dcc/wagtail/models/__init__.py#L1-L10
- The former long function now picks one action. Publish, submit, cancel and save each have their own method. https://github.com/wagtail/wagtail/blob/b111717c4dcc/wagtail/admin/views/pages/edit.py#L596-L632
- A remaining circle, hidden by an import inside a method. https://github.com/wagtail/wagtail/blob/b111717c4dcc/wagtail/models/workflows.py#L223-L228

**What the authors wrote** (the part after the quote is our reading):
- 2020-08-05 (pull request, merged): "No code changes have been made to the views" The file split came first, alone, with 18 commits. The first is a pure rename with no changed lines, and the others mostly move one screen each. https://github.com/wagtail/wagtail/pull/6296
- 2020-08-07 (pull request, merged): "No functional changes here, just a lot of spaghetti cleanup" The function split followed in a second pull request. The author asked reviewers to read it commit by commit. https://github.com/wagtail/wagtail/pull/6306
- 2020-08-07 (commit): "in preparation for splitting into separate methods per action" Lines were put in a better order first, as a separate commit. The next commits took out one action after another. https://github.com/wagtail/wagtail/commit/edb87b1cd972
- 2020-08-17 (commit): "will be picked up by TemplateResponseMixin as the MIME content type for the response" Four days after the merge a regression was fixed. A former local variable had become the field content_type, and the framework uses that name for the type of the response. The fix also added a check of the response header to two tests. https://github.com/wagtail/wagtail/commit/cc2777c5cf9f

## go-gitea/gitea
Gitea, a self-hosted Git service. Its browser code was mostly in one file, index.js, of more than 3,400 lines. License: MIT.

**Limits of this example:** The first split was one large pull request, not a series. The tangled rest went into a file called repo-legacy.js, and it took three more years to empty most of it. One start function still looks for elements on the page to decide what to run. We read the code and did not run it.

**Code and documents:**
- The former collection of leftovers now mostly calls start functions from other files. A comment states what is still open. https://github.com/go-gitea/gitea/blob/6dc95c384f00/web_src/js/features/repo-legacy.ts#L40-L74
- The main file imports one file per feature. https://github.com/go-gitea/gitea/blob/6dc95c384f00/web_src/js/index.ts#L1-L5

**What the authors wrote** (the part after the quote is our reading):
- 2021-09-25 (issue): "is too big to add new code (or modify/debug)" The plan names a daily problem and not a line limit. It also asks for separate files or directories for each feature. https://github.com/go-gitea/gitea/issues/17149
- 2021-10-15 (pull request, merged): "I just did my best to keep original code as before" The split was merged after about 30 hours. Renames and other improvements were listed for later pull requests. https://github.com/go-gitea/gitea/pull/17315
- 2021-11-15 (pull request, merged): "remove messy global variables" Shared variables were removed a month after the move. It also fixed two JavaScript errors. The text does not say whether the split caused them. https://github.com/go-gitea/gitea/pull/17646
- 2024-11-02 (pull request, merged): "There are many problems in old code, but changing them is not in this PR's scope" Three years later the rest was split with the same rule, move only. https://github.com/go-gitea/gitea/pull/32404

## rust-lang/rust
The Rust compiler and standard library. A check refuses files with more than 3,000 lines, unless a comment at the top allows it. License: Apache-2.0 OR MIT.

**Limits of this example:** This is not an ordinary application. It is here because the project uses a limit and also decided against some splits. The issue was still open after seven years. The files that remain are not all "false positives". The one linked here has over 6,000 lines of connected code.

**Code and documents:**
- The check and the comment that switches it off for one file. https://github.com/rust-lang/rust/blob/9431e4e320de/src/tools/tidy/src/style.rs#L692-L701
- A file that uses the exception. It has 6,122 lines in the version we read. The comment gives no reason. https://github.com/rust-lang/rust/blob/9431e4e320de/compiler/rustc_resolve/src/late.rs#L1-L7

**What the authors wrote** (the part after the quote is our reading):
- 2020-07-01 (issue, comment): "The lint is really more for files with large functions, and interdependency that we want to make easier to navigate." The author of the issue agreed that long files with much documentation and separate functions need no split. https://github.com/rust-lang/rust/issues/60302#issuecomment-652402127
- 2021-01-08 (pull request, merged, comment): "this seems to be the cause of a slight perf regression" A split of one file seemed to make the compiler slightly slower. The writer assumed that the compiler optimised the moved code differently. The split was kept. https://github.com/rust-lang/rust/pull/78934#issuecomment-756846927
- 2020-08-19 (pull request, closed without a merge on GitHub): "Split up files with `// ignore-tidy-filelength`" This attempt to split several files at once was closed without a merge. It had conflicts and broken documentation links, and its author had stopped answering. Pull requests for single files were merged later. https://github.com/rust-lang/rust/pull/75701
- 2024-10-10 (issue, comment): "please do not break all of them up in one PR" A project member later asked for one pull request for each large file. https://github.com/rust-lang/rust/issues/60302#issuecomment-2404474391

## Lessons
- Split the file first and the function second. Wagtail did both within eight days in two pull requests, and each was easy to describe.
- Prepare the long function before cutting it. Wagtail joined the lines of each case and reordered them, and then every action came out cleanly.
- Check the names of new fields. Turning local variables into fields is a quick middle step, but it created the one bug that we found in the Wagtail split.
- Expect a remainder. Naming it "legacy" is honest, but only later work makes it smaller. Gitea needed several rounds.
- Use a line limit as a question. The Rust project lets people answer "leave it" with one comment. Ask for a reason in that comment.
- Prefer one file or subject in each pull request. A Rust member asks for this, and an attempt with several files was given up there. Gitea did merge one large split within two days, so it can work when others agree and review quickly.

## What this does not show
['The advice about git blame, squashing, open work and choosing by change frequency is ours. The examples do not measure it.', 'None of the examples proves fewer bugs or faster work after a split.']

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/split-a-huge-file-or-function/
