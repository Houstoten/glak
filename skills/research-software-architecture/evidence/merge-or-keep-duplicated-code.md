# Merge duplicated code or leave the copies

Decide whether similar code in two or more places should become one shared piece, stay as separate copies, or be kept equal by a tool.

## In short

**Usual way:** Most teams merge obvious copies of the same logic into a function in the same codebase, and leave small or uncertain copies alone. The evidence is limited. In a survey with only 34 usable answers, people agreed on simple cases and were divided on others. Keeping copies equal with a tool is unusual. You need more care when the same bug has been fixed in one copy and forgotten in another.

**Choices:**
- Merge into one shared piece. Fits when: The copies express the same rule, must always change together, and a difference between them would be a bug. Examples are a tax calculation, a permission check or the hiding of secrets in logs.
- Keep separate copies. Fits when: The code only looks alike, the copies have different owners or reasons to change, or the piece is a few simple lines.
- Keep copies, and let a tool keep them equal. Fits when: Each part must be readable or shippable alone, but the content should stay the same.
- Split a shared piece that no longer fits. Fits when: It serves uses with different needs, for example through many flags and special cases, or one use suffers from a feature that only another one needs.

**Traps:**
- **A rule that must be the same everywhere has one source.** Without one source or an automatic check, a security fix reaches one copy, and the other still shows the secret.
- **A change for one user of shared code cannot silently change another.** Without tests for each use, a small fix for one screen or service breaks one that its author did not know about.
- **Services that are deployed separately can run with different versions of the shared code.** If all services must update a shared library on the same day, they are no longer independent.

**Try first:** Change one of the copies that must stay equal and run the checks. Expect: The build fails and names the source that must be edited.

**Sources:**
- Are There Functionally Similar Code Clones in Practice?: "about 80 % of the participants agreed to get rid of the clones" https://ar5iv.arxiv.org/html/1803.10542
- Dan Abramov, a developer known for his work on React, about an earlier graphics editor project, 2020: A colleague wrote similar resize code for each shape. Abramov merged it in one night into half the code, without asking, and his boss asked him to undo it. Later the shapes needed many special cases, which were easy in the separate copies. https://overreacted.io/goodbye-clean-code/
- apache/airflow: One source in the repository, but a separate copy inside each released package. Very small functions may simply be duplicated. https://github.com/apache/airflow/blob/4c54c6586561/shared/README.md#L27-L33
- huggingface/transformers: Repeated code in each model file on purpose, with tools that keep the copies equal. https://github.com/huggingface/transformers/blob/c23aa74ff043/docs/source/en/philosophy.md#L48-L55
- getsentry/sentry: Attachments were taken out of the shared file model and got their own storage code. https://github.com/getsentry/sentry/blob/6a0289f7a595/src/sentry/models/eventattachment.py#L85-L98

## Choices
- **Merge into one shared piece.** Fits when: The copies express the same rule, must always change together, and a difference between them would be a bug. Examples are a tax calculation, a permission check or the hiding of secrets in logs. Costs: Every user of the shared code is affected by every change. It needs an owner and its own tests.
- **Keep separate copies.** Fits when: The code only looks alike, the copies have different owners or reasons to change, or the piece is a few simple lines. Costs: A bug fix may be needed in several places, and someone must remember them all.
- **Keep copies, and let a tool keep them equal.** Fits when: Each part must be readable or shippable alone, but the content should stay the same. Costs: You maintain the tool and the check. People must know which copy they may edit.
- **Split a shared piece that no longer fits.** Fits when: It serves uses with different needs, for example through many flags and special cases, or one use suffers from a feature that only another one needs. Costs: A period with old and new versions together, and a data migration if the shared piece also owns stored data.

## What most teams do
Most teams merge obvious copies of the same logic into a function in the same codebase, and leave small or uncertain copies alone. The evidence is limited. In a survey with only 34 usable answers, people agreed on simple cases and were divided on others. Keeping copies equal with a tool is unusual. You need more care when the same bug has been fixed in one copy and forgotten in another.

**The examples below:** Sentry's step of taking one use out of a shared model can happen in any application. The tools of Airflow and Transformers that keep copies equal are special to libraries that ship many separate parts.
- Are There Functionally Similar Code Clones in Practice? (study): "about 80 % of the participants agreed to get rid of the clones" A small 2018 survey; this number is for two simple examples, while about 40 percent wanted to keep both copies in the two harder ones. https://ar5iv.arxiv.org/html/1803.10542
- Go Proverbs (guide): "A little copying is better than a little dependency." A well-known saying in the Go community, which accepts small copies; it is advice and not a measurement. https://go-proverbs.github.io/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Dan Abramov, a developer known for his work on React, about an earlier graphics editor project, 2020:** A colleague wrote similar resize code for each shape. Abramov merged it in one night into half the code, without asking, and his boss asked him to undo it. Later the shapes needed many special cases, which were easy in the separate copies. "My code traded the ability to change requirements for reduced duplication, and it was not a good trade." **For you:** Wait to merge code that only looks alike until you know how the uses will change, and talk to the person who wrote it. https://overreacted.io/goodbye-clean-code/
- **Sandi Metz, a programmer, author and teacher, 2016:** She describes a pattern she saw in several teams. Shared code gets one more parameter for each new need, until nobody understands it. When teams copied the code back into each caller and deleted what that caller did not use, new features became easier again. She gives no numbers and no company names. "Re-introduce duplication by inlining the abstracted code back into every caller." **For you:** If a shared function needs a new flag for one caller, going back to copies is a normal step and not a failure. https://sandimetz.com/blog/2016/1/20/the-wrong-abstraction
- **Segment, a product for customer data, 2018:** Segment put common code for its many services into shared libraries. An update meant testing and deploying dozens of services, so people updated only the one they worked on, and the versions drifted apart. The team joined the services and allowed one version of each dependency. "Eventually, all of them were using different versions of these shared libraries." **For you:** A shared library between services is a cost for each later change. Create one only if you can also update all its users. https://segment.com/blog/goodbye-microservices/

## Patterns in it
- [Strategy](patterns/strategy.md): Shares the common steps and passes in the part that differs. Useful when the differences are few and clear.
- [Bounded Context](patterns/bounded-context.md): Explains why two parts of a business may each keep their own version of a similar concept.
- [Architecture Fitness Function](patterns/architecture-fitness-function.md): An automatic check that fails when copies differ, or when shared code imports something it should not know.
- [Expand-Contract Migration](patterns/expand-contract-migration.md): Moves stored data out of a shared model in steps, while old records can still be read.

## Related pages
- [Share one database, or let each part own its data](share-a-database-or-own-the-data.md)
- [Sell in more countries, currencies and languages](sell-in-more-countries.md)
- [Split a service into several, or keep one with clear parts](split-or-keep-one-service.md)
- [Add a feature to messy code, or split a huge file, without breaking it](add-a-feature-to-messy-code.md)

## How it fits together
Our summary, not evidence.
1. Find all copies and read their history. Did past fixes have to be made in every copy, or did the copies change for different reasons?
2. Ask what should happen if one copy changes tomorrow. If the others must follow, it is one rule. If not, the similarity is accidental.
3. List the differences and decide for each one whether it is intended or a forgotten fix. Do not remove a difference silently.
4. Before merging, write tests that describe what each copy does now, including its differences.
5. Merge the smallest part that is really the same. Leave the rest with its callers.
6. Move one caller at a time and delete its copy.
7. If you keep the copies, write a short comment that says so and names the other place. Add a check if they must stay equal.
8. If a shared piece needs a new flag for one caller, consider copying it back into the callers, removing what each one does not use, and only then looking for what is common.

## What must stay true
- **A rule that must be the same everywhere has one source.** Without one source or an automatic check, a security fix reaches one copy, and the other still shows the secret.
- **A change for one user of shared code cannot silently change another.** Without tests for each use, a small fix for one screen or service breaks one that its author did not know about.
- **Services that are deployed separately can run with different versions of the shared code.** If all services must update a shared library on the same day, they are no longer independent.

## Tests worth having
- **Copies drift:** Change one of the copies that must stay equal and run the checks. Expect: The build fails and names the source that must be edited.
- **Old behaviour kept:** Run the tests written for each original copy against the merged code. Expect: All pass, or each difference was approved and written down.
- **Mixed versions:** Run one service with the old shared version and another with the new one, and exchange messages and stored data in both directions. Expect: Both can read what the other wrote.

## apache/airflow
Apache Airflow, a workflow scheduler. Its server and its task library are separate packages that can be installed together, and they need some of the same code. License: Apache-2.0.

**Chose:** One source in the repository, but a separate copy inside each released package. Very small functions may simply be duplicated.

**Limits of this example:** Links between folders, build settings and checks are needed to make this work. The packages live in one repository, so this does not show how to share code between repositories. Two copies in one process are different objects for Python, and this has caused confusion in tests.

**Code and documents:**
- The project warns against sharing everything. A function of 5 or 10 lines used in two places may be clearer as two copies. https://github.com/apache/airflow/blob/4c54c6586561/shared/README.md#L27-L33
- The reason for not using a normal shared package. Two packages in one environment could need different versions, or every change would have to work with old and new users. https://github.com/apache/airflow/blob/4c54c6586561/shared/README.md#L41-L52
- The build copies shared folders into the task library, including the code that hides secrets. https://github.com/apache/airflow/blob/4c54c6586561/task-sdk/pyproject.toml#L147-L155

**What the authors wrote** (the part after the quote is our reading):
- 2025-07-10 (pull request, merged): "they are small enough that they could just be copied and the duplication wouldn't hurt us long term" The first shared piece was a set of time functions. The authors say that copying would have been acceptable, and used it to try the method. https://github.com/apache/airflow/pull/53149
- 2026-04-26 (commit): "not catch imports that violate distribution boundaries" Checking the folder structure was not enough. A new check stops shared code from importing the application that uses it. https://github.com/apache/airflow/commit/fd36d77d733f
- 2026-12-17 (commit): "cleared a cache no production code reads" A test helper imported a third copy and cleared the wrong cache. Memory, caches and types are not shared between copies. https://github.com/apache/airflow/commit/007d350e5435

## huggingface/transformers
Hugging Face Transformers, a Python library with a large collection of machine learning models. Many models differ only a little. License: Apache-2.0.

**Chose:** Repeated code in each model file on purpose, with tools that keep the copies equal.

**Limits of this example:** This is a library whose users read and change single model files. Most applications do not have that need. The tools are large, and the current guide warns that one source file can also change other models. General code, such as loading and generation, is shared in the normal way.

**Code and documents:**
- The rule names who gains from the repetition, and which code is shared. https://github.com/huggingface/transformers/blob/c23aa74ff043/docs/source/en/philosophy.md#L48-L55
- The first tool. A comment marks a copy, and a check compares it with the original. https://github.com/huggingface/transformers/blob/c23aa74ff043/utils/check_copies.py#L14-L18
- The current method. A short source file inherits from another model, and a tool writes the full file. New marked copies are no longer allowed. https://github.com/huggingface/transformers/blob/c23aa74ff043/AGENTS.md#L40-L47
- A generated copy tells the reader where the source is. https://github.com/huggingface/transformers/blob/c23aa74ff043/src/transformers/models/gemma/modeling_gemma.py#L2-L5

**What the authors wrote** (the part after the quote is our reading):
- 2020-09-17 (pull request, merged): "This way we can be aware of any difference when a fix is made in bert and should be ported to roberta" The danger of copies is the forgotten fix. The authors answered it with a check and not with a shared class. https://github.com/huggingface/transformers/pull/7219
- 2024-09-24 (pull request, merged): "without going through 10 layers of abstractions" After four years they made contributions shorter, but kept complete files for readers. https://github.com/huggingface/transformers/pull/33248

## getsentry/sentry
Sentry, an error tracking application. One shared model stored every kind of file, including attachments sent with errors. License: FSL-1.1-ALv2.

**Chose:** Attachments were taken out of the shared file model and got their own storage code.

**Limits of this example:** The shared model still exists, so this does not show that it was wrong for every use. The new code later grew a base class of its own for two kinds of attachment. The pull requests name the problems but give no measured result after the change.

**Code and documents:**
- Attachments have their own storage rules. This store does not search for duplicate content, which had slowed them down in the shared model. The same file also supports a newer storage service. https://github.com/getsentry/sentry/blob/6a0289f7a595/src/sentry/models/eventattachment.py#L85-L98
- The shared model still exists for other uses. https://github.com/getsentry/sentry/blob/6a0289f7a595/src/sentry/models/files/file.py#L16-L18

**What the authors wrote** (the part after the quote is our reading):
- 2023-11-08 (pull request, merged): "making it hard to distinguish different usecases like attachments and debug files" The files looked alike but had different needs. The same text says that removing duplicate content was a bottleneck for attachments and had caused an incident. https://github.com/getsentry/sentry/pull/59608
- 2023-11-13 (pull request, merged): "that was causing issues with the previous version" The first version was reverted because of a database check on a new column, and then sent again. Splitting a stored model is a data migration with its own risks. https://github.com/getsentry/sentry/pull/59845
- 2025-06-18 (pull request, merged): "it is high time to remove the backwards compatibility code" The old reading code stayed for 17 months, although attachments live for 30 days. Undoing a shared model takes long when it owns stored data. https://github.com/getsentry/sentry/pull/93804

## paperless-ngx/paperless-ngx
Paperless-ngx, a document archive built with Django. The example is one test file. License: GPL-3.0.

**Chose:** A test keeps a frozen copy of an old index layout and does not import the current one.

**Limits of this example:** This is one small case. It supports copying for old formats and not for normal application code.

**Code and documents:**
- The copy must describe what older versions wrote to disk, so it must not follow later changes. The comment says so. https://github.com/paperless-ngx/paperless-ngx/blob/c4b1c264c9e6/src/documents/tests/search/test_schema_version.py#L38-L43

## Lessons
- Decide by the reason to change and not by how similar the text is. Two equal functions with different owners are often two rules.
- Do not wait for a fixed number of copies. One wrong copy of a security rule is too many, while three similar form screens may be fine.
- Write down that a copy is intended, and why. Paperless-ngx and Transformers both do this next to the code.
- If copies must stay equal, let a check prove it. Transformers added one in the same pull request as its first marked copies.
- Between services, share stable and technical code first. Sharing business models ties the services together. If you share, let each service choose when to update.
- Undoing a shared piece is normal. Sentry gave attachments their own code and did not remove the shared model.
- Tests, old database migrations and old format readers should often keep their own copy, because the past must not change with the present.

## What this does not show
No example measures bugs or work time before and after merging. We did not find a pull request in which an ordinary application copied a shared function back into its callers and explained the result, so that step is our advice; Sentry is the closest case. No example shares a library between separate repositories. The advice on services is our interpretation of Airflow's version problem.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/merge-or-keep-duplicated-code/
