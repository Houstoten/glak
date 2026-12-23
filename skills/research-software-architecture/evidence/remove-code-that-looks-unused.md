# Remove code, jobs, endpoints and columns that look unused

Delete something that seems dead, such as a function, page, API address, scheduled job, setting, flag, index or database column. First show that nobody uses it, also in ways that a code search cannot see, and remove it in steps that can be undone for as long as possible.

## In short

**Usual way:** Most teams let the editor, compiler or a checker report unused variables and imports, and delete larger things after a text search and a question to colleagues. In our judgement few measure the use first. For database columns and background jobs, the guides of large Rails applications ask for two or three releases. You need these steps when several versions run together, or when others can call the code.

**Simpler option:** For code inside one program, search the whole repository for the name as text, delete it, build, run the tests, and release it as a small separate change. Version control is the way back, so do not keep it as a comment. This is enough when nothing outside the program can call it, nothing loads it by a name built at run time, and it owns no stored data, queued jobs or settings. Otherwise use the steps below.

**Too much when:** A private function in a compiled language without reflection has no caller, and the build passes without it. Delete it in one commit. The thing was added in the current branch and was never released.

**Traps:**
- **Nothing that is still running needs what is removed.** Without a separate later step, a column is dropped while old servers still list it in every query. All saves on these servers fail until the release is finished.
- **Zero uses means that the measurement works and covered the rare cases.** Logs cover two weeks. The export runs once a quarter and fails for the finance team a month later.
- **Jobs already waiting can still be processed.** Without a waiting period for task-queues, a worker takes an old job, cannot find its class, retries it many times and finally loses it.
- **Stored values that name the removed thing are cleaned or still understood.** A permission is deleted from the code, but customers' records still contain it. Opening such a record gives an error.

**Try first:** Apply the database change while the previous version of the application and its workers are still running. Expect: They read and write without errors.

**Sources:**
- GitLab developer documentation, removing worker classes: "To remove a worker class, follow these steps over three minor releases" https://docs.gitlab.com/development/sidekiq/compatibility_across_updates/
- Buffer, a small company with a social media tool, 2026: Buffer found seven background jobs and workers that had run for up to five years without use. They looked up in the history why each one was made, logged for a few days, and removed them one by one. Nothing broke. https://buffer.com/resources/infrastructure-refactoring/
- mastodon/mastodon: Four tables and a column are dropped. The file now lies in the folder for steps that run after the new version is deployed. https://github.com/mastodon/mastodon/blob/aa681189f3ef/db/post_migrate/20240720140205_drop_end_to_end_message_tables.rb#L3-L15
- discourse/discourse: A database trigger that makes writes to an old column fail, so a forgotten writer is found before the column is dropped. https://github.com/discourse/discourse/blob/6693a3b5545d/lib/migration/column_dropper.rb#L7-L28
- getsentry/sentry: Starting files that the tool must treat as used, because their import path is built at run time. https://github.com/getsentry/sentry/blob/16d9b182dbe5/knip.config.ts#L5-L12

## Fits when
- A tool or a search finds no caller, or a feature was switched off long ago.
- People still maintain, translate, test and upgrade code that nobody seems to need.
- An old endpoint, job or column makes a change or a security review harder.

## Too much when
- A private function in a compiled language without reflection has no caller, and the build passes without it. Delete it in one commit.
- The thing was added in the current branch and was never released.

## Simpler option
For code inside one program, search the whole repository for the name as text, delete it, build, run the tests, and release it as a small separate change. Version control is the way back, so do not keep it as a comment. This is enough when nothing outside the program can call it, nothing loads it by a name built at run time, and it owns no stored data, queued jobs or settings. Otherwise use the steps below.

## What most teams do
Most teams let the editor, compiler or a checker report unused variables and imports, and delete larger things after a text search and a question to colleagues. In our judgement few measure the use first. For database columns and background jobs, the guides of large Rails applications ask for two or three releases. You need these steps when several versions run together, or when others can call the code.

**The examples below:** The two-step order for columns and jobs in Mastodon, Discourse and Sentry is usual for applications that update without a stop. Measuring index use for months, as Saleor did, needs access to busy production systems and is more than most teams do.
- GitLab developer documentation, removing worker classes (guide): "To remove a worker class, follow these steps over three minor releases" A large Rails application first stops creating the job, then removes waiting jobs, then deletes the class. https://docs.gitlab.com/development/sidekiq/compatibility_across_updates/
- GitLab developer documentation, avoiding downtime in migrations (guide): "Ignoring and dropping columns should not occur simultaneously in the same release." A column is first hidden from the application and dropped in a later release. https://docs.gitlab.com/development/database/avoiding_downtime_in_migrations/
- ESLint documentation, rule no-unused-vars (official docs): "Variables that are declared and not used anywhere in the code are most likely an error due to incomplete refactoring." The recommended settings of a widely used JavaScript checker report unused variables by default, but only inside one file. https://eslint.org/docs/latest/rules/no-unused-vars

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Buffer, a small company with a social media tool, 2026:** Buffer found seven background jobs and workers that had run for up to five years without use. They looked up in the history why each one was made, logged for a few days, and removed them one by one. Nothing broke. "Before removing anything, we added logging to verify these processes weren't quietly doing something important we'd missed." **For you:** This order is enough for a small team. A few days of logs do not cover a job that runs monthly or yearly, so wait longer for those. https://buffer.com/resources/infrastructure-refactoring/
- **Linear, a company with a project tracking product, 2024:** A migration emptied new tables that no customer used, with TRUNCATE and CASCADE. CASCADE also emptied every table that pointed to them, so comments, notifications and descriptions of customers were lost. The author and the reviewers missed it. Linear was offline for one hour and restored over 99% of the lost data within 36 hours. "The new tables were only used by engineers developing the feature and not used by actual users yet, so we deemed deletion safe." **For you:** Ask what else a delete command touches, not only whether the thing itself is used. Do not use CASCADE in a clean-up, and practise the restore. https://linear.app/blog/linear-incident-on-jan-24th-2024
- **Doug Seven, a software manager, about the trading firm Knight Capital, based on the public report of the US regulator, 2014:** Knight left code in place that it had not used for eight years, and gave its old flag a new meaning. In the 2012 release one of eight servers did not get the new version, so the flag started the dead code there, and it sent wrong orders to the market. "The code that that was updated repurposed an old flag that was used to activate the Power Peg functionality." **For you:** Dead code that a flag can start is a risk. Remove it as its own release, check that every server has the new version, and never use an old flag name again. https://dougseven.com/2014/04/17/knightmare-a-devops-cautionary-tale/

## Patterns in it
- [Expand-Contract Migration](patterns/expand-contract-migration.md) (optional): Needed for every column or table. First no running code reads or writes it, then it is dropped in a later release.
- [Structured Logging](patterns/structured-logging.md) (optional): Records each use of the suspected entry point with the caller, so silence can be measured and a late user can be named.
- [Metrics Collection](patterns/metrics-collection.md) (optional): Counts the uses over a long time, when single log lines are too many or are deleted too early.
- [Database Backup and Restore](patterns/database-backup.md) (optional): The only way back after stored data was dropped. Test that the needed table can be restored from it.
- [Feature Toggle](patterns/feature-toggle.md) (optional): Switches the thing off for a while before it is deleted. Going back is then a setting and not a release.
- [API Versioning](patterns/api-versioning.md) (optional): For outside callers, announces the removal and gives a date and a replacement.
- [Task Queues](patterns/task-queues.md) (optional): Keeps the old job's code until all queued and delayed copies have been processed.
- [Rolling Deployment](patterns/rolling-deployment.md) (optional): The reason for separate steps. During a release old and new versions run together, and the old one still uses what the new one no longer needs.

## Related pages
- [Change a public API without breaking the programs that use it](change-a-public-api-without-breaking-clients.md)
- [Roll out features gradually](roll-out-features-gradually.md)
- [Build and release software through a fast and safe pipeline](build-a-deploy-pipeline.md)
- [Manage settings for development, test and production](manage-configuration-across-environments.md)

## How it fits together
Our summary, not evidence.
1. Say what kind of thing it is and who could reach it. The kinds are private code, code loaded by name, a job, a page or API, a shared package, a setting or flag, and stored data.
2. In a language with fixed types, let the compiler or a tool list code without callers. In Python, Ruby, PHP and JavaScript a tool only gives candidates, because a name can be built from text at run time. Java, C# and Go programs can also find code by name (reflection), and frameworks do this through marks, settings and naming rules.
3. Search for the name as plain text everywhere, including parts of it and the spelling used in addresses, settings and the database. Look in templates, configuration, routes, translation files, build and deployment scripts, scheduled tasks, dashboards, reports, database triggers and views, other repositories and plugins.
4. Read the history. Find out why it was added and which change removed the last caller. Ask the owner. A rare use, such as a yearly report, a restore script or a right by law, does not appear in recent logs.
5. If anything outside the code, or a name built at run time, can reach it, measure. Log or count every use with the caller, and wait at least one full business cycle. Check that the counter works by using the thing once yourself.
6. Tell outside users, give a replacement and a date, and return a clear error at the end. The page change-a-public-api-without-breaking-clients goes deeper.
7. Switch it off before you delete it when the risk is real. Keep the code for a short, fixed time and have an owner for the date. Compare errors and support questions.
8. For a job, first stop everything that creates it, including the schedule. Keep a version that does nothing or finishes safely until the queue, the delayed jobs, the retries and the store of failed jobs are empty. Then delete it.
9. For a flag, first remove its use in the code and keep the winning side. Release that everywhere, also to browsers and phones that still run old code. Only then remove the stored value and the registration of the name, in the order that your flag system needs. While old code still reads the flag, a missing value can switch the feature off.
10. For a column or table, stop using it and make the code ignore it, also in model lists and "select all" queries. Release this to every server and worker. If a new row must have a value there, first make the column optional or give it a default, or every insert fails. Drop it in a later release, never in the one that removes the code, after a backup and when you will not go back to a version that uses it. The page zero-downtime-schema-change explains the locks. Before you empty or drop a table, list what points to it, and never use CASCADE for this: it also empties or removes the tables or links that depend on it.
11. For an index, count its reads on every database server, also on the copies used for reading. An index without reads can still be needed, because it forbids duplicate values or supports a link between tables.
12. Remove what belonged to it, such as tests, permissions, settings, translations, packages, alerts and stored values that name it. Use small changes with one subject each.
13. Watch after the release, and write in the change how to bring it back.

## What must stay true
- **Nothing that is still running needs what is removed.** Without a separate later step, a column is dropped while old servers still list it in every query. All saves on these servers fail until the release is finished.
- **Zero uses means that the measurement works and covered the rare cases.** Logs cover two weeks. The export runs once a quarter and fails for the finance team a month later.
- **Jobs already waiting can still be processed.** Without a waiting period for task-queues, a worker takes an old job, cannot find its class, retries it many times and finally loses it.
- **Stored values that name the removed thing are cleaned or still understood.** A permission is deleted from the code, but customers' records still contain it. Opening such a record gives an error.
- **The way back is known before each step.** Code comes back from version control in minutes. A dropped column does not. Without a backup or export the data is gone.

## Tests worth having
- **Old version against the new database:** Apply the database change while the previous version of the application and its workers are still running. Expect: They read and write without errors.
- **Old job in the queue:** Put a job in the queue with the old version, also a delayed one, then release the removal. Expect: It finishes, or ends in a known state without endless retries.
- **Old stored values:** Load records created years ago that contain the removed type, status, permission or setting. Expect: They open and can be saved.
- **Production build and start:** Build as for production and start every program, command and scheduled task, not only the tests. Expect: All start. Code loaded by name is not reached by a type check.
- **Way back:** On a copy, undo each step, including the database step. Expect: It works, or the plan states clearly from which step it no longer does.

## mastodon/mastodon
Mastodon, a social network server written with Ruby on Rails. It removed the server part of encrypted messages, which, as far as the author knew, was never switched on. License: AGPL-3.0.

**Limits of this example:** Code and tables were removed in one pull request, and the order had to be repaired. Neither migration can be undone. We found no check in the pull request of how many records contained the removed permission.

**Code and documents:**
- Four tables and a column are dropped. The file now lies in the folder for steps that run after the new version is deployed. https://github.com/mastodon/mastodon/blob/aa681189f3ef/db/post_migrate/20240720140205_drop_end_to_end_message_tables.rb#L3-L15
- The removed permission name is also deleted from stored applications and access tokens. https://github.com/mastodon/mastodon/blob/aa681189f3ef/db/post_migrate/20240916190140_remove_crypto_scope_values.rb#L3-L16

**What the authors wrote** (the part after the quote is our reading):
- 2024-07-29 (pull request, merged): "This feature is the largest chunk of untested unused code in the app, I suspect" The author was not sure, and said so. They asked for tests instead if there was a plan to use the feature. https://github.com/mastodon/mastodon/pull/31193
- 2024-09-16 (pull request, merged, comment): "it existed in the UI when creating an application, was documented and was accepted when creating an application via API" Although the feature was believed to be inactive, its permission name could be chosen and saved. A reviewer saw this and expected errors on pages that show such records. A clean-up of stored values was added. https://github.com/mastodon/mastodon/pull/31193#issuecomment-2353388370
- 2024-09-18 (pull request, merged): "Fix rolling updates by moving DropEndToEndMessageTables to post-deployment migrations" The tables were dropped before the new version was running. The next day this was changed, so old servers no longer meet missing tables. https://github.com/mastodon/mastodon/pull/31963
- 2024-09-18 (pull request, merged, comment): "caused some errors in Sidekiq for links processed during migration but otherwise fine" One server operator had already seen failing background jobs during the update. https://github.com/mastodon/mastodon/pull/31963#issuecomment-2358683353

## discourse/discourse
Discourse, forum software written with Ruby on Rails and used with many plugins. License: GPL-2.0.

**Limits of this example:** The marks for dropped columns stay for a long time, and one early removal of such marks had to be undone. Old columns are dropped in a step after the deployment, not always in a later release.

**Code and documents:**
- A database trigger that makes writes to an old column fail, so a forgotten writer is found before the column is dropped. https://github.com/discourse/discourse/blob/6693a3b5545d/lib/migration/column_dropper.rb#L7-L28
- The model hides an old column from the application, so queries do not name it. https://github.com/discourse/discourse/blob/6693a3b5545d/app/models/category.rb#L3-L6
- Calls to old functions write a warning with the place of the caller and the planned version of the removal. The same warning is logged at most once an hour. https://github.com/discourse/discourse/blob/6693a3b5545d/lib/discourse.rb#L1198-L1223

**What the authors wrote** (the part after the quote is our reading):
- 2024-05-06 (pull request, merged): "We can't delete these until after the post-deploy migrations have been promoted to pre-deploy migrations" Marks for columns that were "already dropped" had been removed as unused earlier that day (pull request 26875). They were still needed. Our explanation is that during an update the new code runs before the late step drops the column. https://github.com/discourse/discourse/pull/26887
- 2024-05-06 (pull request, merged): "The columns have already been dropped in" This is the removal that was undone. The author saw a finished drop in the code. That does not mean that it had finished in every installation. https://github.com/discourse/discourse/pull/26875
- 2018-10-08 (commit): "delayed drop doesn't ensure that it only runs after the latest application code has been deployed" Earlier, columns were dropped after a fixed waiting time. The team replaced this with a step that is run after the servers have the new code, because time alone proves nothing. https://github.com/discourse/discourse/commit/40fa96777dda

## getsentry/sentry
Sentry, an error monitoring application with a Python server and a large browser application. License: FSL-1.1-Apache-2.0.

**Limits of this example:** Sentry runs its own releases often, so "one release" can be short. Self-hosted products need longer. A tool finds unused browser code, but it needs a hand-written list of files that are loaded in ways it cannot see.

**Code and documents:**
- Starting files that the tool must treat as used, because their import path is built at run time. https://github.com/getsentry/sentry/blob/16d9b182dbe5/knip.config.ts#L5-L12
- A package that only looks unused is listed with the reason. https://github.com/getsentry/sentry/blob/16d9b182dbe5/knip.config.ts#L62-L69
- The order for deleting a flag. Browser checks go first, then the server code with the registration, and the stored value last. Each step waits until the one before runs everywhere. https://github.com/getsentry/sentry/blob/16d9b182dbe5/docs/options.md#L32-L40

**What the authors wrote** (the part after the quote is our reading):
- 2026-12-10 (pull request, merged): "stay registered for one deploy. They mark queued runs and commands failed, and a follow-up deletes them." The starting points were removed first. The job names stayed, so that waiting messages had an end. The author also counted about 96 uses in 30 days and named the source of the number. https://github.com/getsentry/sentry/pull/134423
- 2026-12-11 (pull request, merged): "left them registered for one deploy so queued messages could drain" The second step deleted the jobs some days later. https://github.com/getsentry/sentry/pull/134566
- 2026-12-14 (pull request, merged): "The detector was turned off in every region by" The scheduled job was switched off by a setting before its code was deleted. The issue type stayed, because old records still use it. https://github.com/getsentry/sentry/pull/134805
- 2026-12-14 (pull request, merged): "remove frontend flag checks before the backend registration" The project's present instructions. They replaced a text from August 2026 (pull request 121842), which removed the value before the registration. That order no longer fits Sentry's flag system. Both texts agree that no running code may read the flag when its value goes. https://github.com/getsentry/sentry/pull/134817

## saleor/saleor
Saleor, an online shop server written with Django. License: BSD-3-Clause.

**Limits of this example:** The numbers come from the production systems that the authors can see. Someone who runs Saleor alone, with own reports, could still use an index.

**Code and documents:**
- The index is dropped without blocking the table, and the step contains the command that builds it again. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/account/migrations/0106_drop_idx_user_full_name.py#L11-L23
- Another unused index is removed with the tool of the framework. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/order/migrations/0229_remove_order_search_gin.py#L12-L17

**What the authors wrote** (the part after the quote is our reading):
- 2026-11-20 (pull request, merged): "covering five to ten months of traffic on writers and read replicas" The authors measured for months, on servers for writing and for reading. A few indexes still had some reads, such as 73 in ten months. For each index they also explained from the queries why it is not needed. https://github.com/saleor/saleor/pull/20039
- 2023-09-05 (issue): "Django has no build-in mechanism for dropping unexpected tables." Removing a package left its tables in the database. A user reported that this broke tools that copy the database. A later migration dropped them. https://github.com/saleor/saleor/issues/13896

## Lessons
- "Never switched on" does not mean "never stored". Search the data as well as the code. Mastodon found a permission name in customer records only through review.
- Drop tables and columns after the new version is everywhere. Mastodon and Discourse both had to repair this order. Their late step protects running servers, but only a later release also keeps the way back open.
- Remove a job in two releases, first its callers and then its code, as Sentry did.
- Combine a measurement with an explanation. Saleor had months of numbers and also a reason from the queries.
- Treat the result of a tool as a list of questions. Sentry's configuration shows which kinds of use it misses.
- Let forgotten users identify themselves. A warning with the caller's place, or a refused write in a test system, finds them before the deletion.
- Keep small removals separate. If one was wrong, only that one comes back.

## What this does not show
['The waiting time of one business cycle, the search list and the test of the counter are our advice.', 'None of the examples shows the full removal of a public API with outside callers. We found no numbers on how often such removals cause failures.']

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/remove-code-that-looks-unused/
