# Upgrade a major framework version or replace a dead dependency

Move a live application to a new major version of its framework, or away from a library that is no longer maintained, in steps that can be released and undone, without losing stored data.

## In short

**Usual way:** The usual way is to go up one version at a time, fix deprecation warnings first, run the tests, and release the upgrade in one normal deploy. We are fairly sure of this, because the Django and Rails guides both describe it. Running two framework versions side by side is not usual. Consider it when the upgrade branch lives for weeks, or when stored data must be read by both versions.

**Simpler option:** Go to the last release of your current major version, fix every deprecation warning (a notice that a feature will be removed), then change the version in one small pull request with all tests, and release it alone. Keep the old settings and data formats in that release and change them later. This is enough for many applications.

**Too much when:** It is a small version with no breaking changes for you. Update, run the tests and release. The library is used in a few places and stores nothing. Replace it in one change.

**Traps:**
- **The main branch can be released on every day of the upgrade.** Without branch-by-abstraction, the work lives on a long branch. It conflicts with daily changes, and everything arrives in production at once.
- **The number of old uses never grows.** Without architecture-fitness-function, other developers add new calls to the old library while you remove the existing ones.
- **Old and new servers can read each other's data for as long as both may run.** Without expand-contract-migration, a session written by a new server logs the user out on an old one, or a queued job fails after a rollback.
- **Going back is possible until a step that is announced as final.** If the new version changes data in place on first start, reinstalling the old version does not help. Only a backup does.

**Try first:** Run the new version on a copy of production, create sessions, cache entries and jobs, then start the old version on the same data. Expect: Users stay logged in and jobs run, or the release notes say that going back is not possible and a tested backup exists.

**Sources:**
- Upgrading Ruby on Rails: "it's best to move slowly, one minor version at a time" https://guides.rubyonrails.org/upgrading_ruby_on_rails.html
- Lob, a service that sends printed mail through an API, 2022: The new version of their Node.js framework changed almost every handler, in 13 repositories and over 100 plugins. Four engineers ran old and new side by side and began with 5% of the traffic. An internal library had fixes that never reached its main branch, and this caused the incident. Going back was quick. https://lob.com/blog/javascript-framework-updates
- discourse/discourse: During the change, the browser tests ran on the old version, and one job also ran them on the new version. https://github.com/discourse/discourse/blob/16b6e869320a/.github/workflows/tests.yml#L306-L313
- paperless-ngx/paperless-ngx: The stored format has a version. It was raised even when only the way the library shortens words changed, because old entries would no longer match. https://github.com/paperless-ngx/paperless-ngx/blob/c4b1c264c9e6/src/documents/search/_schema.py#L25-L40
- immich-app/immich: In the overlap, the server finishes the old library's migrations if its table exists, then runs the new library's migrations. https://github.com/immich-app/immich/blob/160bb492a2ae/server/src/repositories/database.repository.ts#L204-L227

## Fits when
- The new version removes or changes things that your code, plugins or stored data use.
- A dependency gets no more fixes, or blocks the upgrade of something else.
- The application must keep working during the change.

## Too much when
- It is a small version with no breaking changes for you. Update, run the tests and release.
- The library is used in a few places and stores nothing. Replace it in one change.
- The application can be stopped and restored from a backup without harm.

## Simpler option
Go to the last release of your current major version, fix every deprecation warning (a notice that a feature will be removed), then change the version in one small pull request with all tests, and release it alone. Keep the old settings and data formats in that release and change them later. This is enough for many applications.

## What most teams do
The usual way is to go up one version at a time, fix deprecation warnings first, run the tests, and release the upgrade in one normal deploy. We are fairly sure of this, because the Django and Rails guides both describe it. Running two framework versions side by side is not usual. Consider it when the upgrade branch lives for weeks, or when stored data must be read by both versions.

**The examples below:** Paperless-ngx is closest to an ordinary team, with one change and a rebuilt index. Discourse and Immich kept two versions or libraries together because of their size and their many outside users, and n8n maintaining its own copy of a library is rare.
- Upgrading Ruby on Rails (official docs): "it's best to move slowly, one minor version at a time" Rails gives small version steps with tests as the normal upgrade process. https://guides.rubyonrails.org/upgrading_ruby_on_rails.html
- Django documentation, how to upgrade Django (official docs): "it’s usually easier to upgrade through each feature release incrementally" Django recommends the same step-by-step way and asks you to resolve deprecation warnings first. https://docs.djangoproject.com/en/5.2/howto/upgrade-version/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Lob, a service that sends printed mail through an API, 2022:** The new version of their Node.js framework changed almost every handler, in 13 repositories and over 100 plugins. Four engineers ran old and new side by side and began with 5% of the traffic. An internal library had fixes that never reached its main branch, and this caused the incident. Going back was quick. "We had a major incident early on resulting in all traffic being diverted back to v16." **For you:** Send a small share of traffic to the new version first and keep the old one running. Compare the percentage of errors, not the number, because a small share always gives few errors. https://lob.com/blog/javascript-framework-updates
- **Molly Struve, engineer, about Kenna Security, a security product, 2019:** They upgraded a search cluster of 21 servers by one major version. It crashed under normal traffic, and the product was down or slow for almost a week. Going back needed a new cluster and a copy of all data, about 5 days. The cause was a bug in the new version. They had not tested it under load. "We soon learned that once we had upgraded we couldn't actually rollback." **For you:** Before an upgrade that touches stored data, try the way back and measure how long it takes. Test with real load too. Crashes on developers' machines had been a warning. https://dev.to/molly/keep-calm-and-upgrade-on-29bi
- **GitHub, a site for hosting code, 2018:** The upgrade took a year and a half. It began with one engineer and volunteers and ended with four full-time engineers. They did not use a long branch. The application could start with the old or the new version, and tests ran on both. The new version went first to a part of the servers at quiet hours. "Upgrade early and upgrade often." **For you:** Make the same code run on both versions and merge every day. A team that upgrades each year does not need a project of this size. https://github.blog/engineering/upgrading-github-from-rails-3-2-to-5-2/

## Patterns in it
- [Branch by Abstraction](patterns/branch-by-abstraction.md): Puts the old and new library behind one place in your code, or makes the code work with both framework versions, so work can be merged in small steps.
- [Architecture Fitness Function](patterns/architecture-fitness-function.md): Automatic checks that make new deprecation warnings fail the tests and stop new code from using the old library.
- [Expand-Contract Migration](patterns/expand-contract-migration.md) (optional): Required when the library writes data that outlives a release, such as cookies, cache entries, queued jobs or files. First read both formats, then write the new one, then stop reading the old one.
- [Canary Deployment](patterns/canary-deployment.md) (optional): Gives the new version to a small part of the traffic first, so problems that tests miss affect few users.
- [Feature Toggle](patterns/feature-toggle.md) (optional): Chooses the old or the new library at run time. A framework version usually needs a build-time choice instead.
- [Reconciliation](patterns/reconciliation.md) (optional): Compares old and new results or databases before the old one is removed.
- [Semantic Versioning](patterns/semantic-versioning.md): Shows where breaking changes are expected. The page goes through one major version at a time.
- [Trunk-Based Development](patterns/trunk-based-development.md): Merges the upgrade in small steps, so that main can be released every day and no long branch grows.

## Related pages
- [Roll out features gradually](roll-out-features-gradually.md)
- [Add a feature to messy code, or split a huge file, without breaking it](add-a-feature-to-messy-code.md)
- [Replace a legacy module without a big-bang switch](replace-a-legacy-module-gradually.md)
- [Change a public API without breaking the programs that use it](change-a-public-api-without-breaking-clients.md)

## How it fits together
Our summary, not evidence.
1. List what the dependency touches. Include direct calls, plugins, settings, other packages that need it, and everything it writes, such as sessions, caches, queues, search indexes and its own migration table.
2. Read the upgrade notes for every major version in between. Go one major version at a time if the project asks for it. Find out whether you can go back at all. Some databases and search engines cannot open their data with the old version again, so the way back is a copy that you have tested.
3. Add tests for behaviour you rely on that has none, at the edges that users see.
4. On the old version, turn deprecation warnings into test failures. Keep a short list of known ones and only make it shorter.
5. Merge changes that work with both versions, one by one. Use an automatic rewriting tool (a codemod) for repeated edits, in a commit without manual changes, and review samples.
6. Run the tests on both versions. Lock the exact packages for each. Agree on a date for ending support of the old one.
7. Release the version change alone, first to a small group. Do not change data formats or new default settings in the same release. Watch errors, speed, memory and jobs. Compare the share of failed requests, not their number, because the small group has less traffic. Test a new version of a data store under realistic load before.
8. For each stored format, first release code that reads old and new. Write the new one only when no running server or possible rollback needs the old one.
9. Turn on new framework defaults one at a time.
10. Remove the old version, the temporary code and the old readers after the longest life of the old data has passed.

## What must stay true
- **The main branch can be released on every day of the upgrade.** Without branch-by-abstraction, the work lives on a long branch. It conflicts with daily changes, and everything arrives in production at once.
- **The number of old uses never grows.** Without architecture-fitness-function, other developers add new calls to the old library while you remove the existing ones.
- **Old and new servers can read each other's data for as long as both may run.** Without expand-contract-migration, a session written by a new server logs the user out on an old one, or a queued job fails after a rollback.
- **Going back is possible until a step that is announced as final.** If the new version changes data in place on first start, reinstalling the old version does not help. Only a backup does.

## Tests worth having
- **Roll back with new data:** Run the new version on a copy of production, create sessions, cache entries and jobs, then start the old version on the same data. Expect: Users stay logged in and jobs run, or the release notes say that going back is not possible and a tested backup exists.
- **Mixed servers:** Run old and new servers together and send one user's requests to both in turn. Expect: No errors from unreadable cookies, cache entries or missing browser files.
- **Skipped version:** Upgrade directly from the oldest installed version, and also from an empty installation. Expect: It succeeds, or it stops before changing anything and names the version to install first.
- **Interrupted conversion:** Kill the process in the middle of rebuilding or converting stored data, then start again. Expect: The incomplete result is detected and the work is repeated. It is not used as if it were complete.
- **Saved user input:** Run stored searches, filters, templates and settings from production through the old and the new library and compare results. Expect: The results match, or each difference is known. Shorter result lists are reported as well as errors.
- **New deprecated use:** Add a call to a deprecated function and run the tests. Expect: They fail and name the caller.

## discourse/discourse
Discourse, a forum application with a Ruby on Rails server and an Ember browser client. Many sites add their own plugins and themes. License: GPL-2.0.

**Limits of this example:** The two Ember versions were a build-time choice for a whole site, so one site could not send a share of its visitors to the new one. Two dependency files needed extra scripts and checks. The Rails upgrade had no such switch that we found. It was merged and reverted several times, and the messages do not say why. A long list of silenced warnings remains. We read the code and did not run it.

**Code and documents:**
- During the change, the browser tests ran on the old version, and one job also ran them on the new version. https://github.com/discourse/discourse/blob/16b6e869320a/.github/workflows/tests.yml#L306-L313
- A deprecation warning fails the test unless it is on the list of exceptions. https://github.com/discourse/discourse/blob/ed0266b1db6b/frontend/discourse/tests/helpers/raise-on-deprecation.js#L12-L38
- Commits made by a codemod are listed, so the tool that shows who last changed a line can skip them. https://github.com/discourse/discourse/blob/ed0266b1db6b/.git-blame-ignore-revs#L78-L84
- Framework defaults, the cookie format and the cache format are separate settings. https://github.com/discourse/discourse/blob/ed0266b1db6b/config/application.rb#L93-L112

**What the authors wrote** (the part after the quote is our reading):
- 2023-11-27 (commit): "Supporting two ember versions simultaneously obviously carries significant overhead" The authors accepted two versions for a short time only. The new version became the default on 10 January 2024, and the switch was removed on 26 February. https://github.com/discourse/discourse/commit/16b6e869320a
- 2024-01-02 (pull request, merged): "a date when they will be deploying the Ember 5 upgrade" Site administrators saw a warning in the application that named a theme or plugin that needed an update. A hosting provider could add the date of the change. https://github.com/discourse/discourse/pull/25091
- 2024-06-18 (pull request, merged): "DEV: Revert rails 7.1 upgrade" The first Rails 7.1 merge was undone on the same day, together with three follow-up fixes. Later attempts were reverted on 20, 21 and 26 June, in the pull requests 27552, 27566 and 27625. The version merged on 4 July is followed by a cleanup and, in August, the new defaults. A small change that can be reverted made this possible. https://github.com/discourse/discourse/pull/27522
- 2026-09-21 (commit): "but reject legacy" In October 2025 the cookie setting changed to one that writes the new format and still accepts the old one (message_pack_allow_marshal). Almost a year later the old format was refused. https://github.com/discourse/discourse/commit/b050ca5b55f6

## paperless-ngx/paperless-ngx
Paperless-ngx, a self-hosted document archive built with Django. It replaced a job library in 2022 and its full-text search library in 2026. License: GPL-3.0.

**Limits of this example:** The search change was one pull request with no period in which both libraries answered and were compared. The index is rebuilt from the documents, which only works because it is not the original data. Problems with saved searches appeared after the release.

**Code and documents:**
- The stored format has a version. It was raised even when only the way the library shortens words changed, because old entries would no longer match. https://github.com/paperless-ngx/paperless-ngx/blob/c4b1c264c9e6/src/documents/search/_schema.py#L25-L40
- A file marks a rebuild that has not finished, so the next check repeats it. https://github.com/paperless-ngx/paperless-ngx/blob/c4b1c264c9e6/src/documents/search/_schema.py#L285-L297
- A test starts from the layout that a released version left on disk. https://github.com/paperless-ngx/paperless-ngx/blob/c4b1c264c9e6/src/documents/tests/search/test_schema_version.py#L123-L139

**What the authors wrote** (the part after the quote is our reading):
- 2022-05-23 (pull request, merged): "not to fully maintain (bug fixing, etc), but to allow its dependencies to be updated" When the job library had no updates for about 11 months, the first answer was a fork. The author lists more code to maintain as the disadvantage. https://github.com/paperless-ngx/paperless-ngx/pull/1014
- 2022-09-26 (pull request, merged): "remaining unmaintained and myself being the main keeper of our own copy of it" Four months later the fork was given up for Celery, a maintained library. The author tested upgrades from three released versions and about 1000 files. https://github.com/paperless-ngx/paperless-ngx/pull/1648
- 2026-06-15 (pull request, merged): "every new query shape meant bolting on another rule" Users type and save searches in the old library's language. Translating it with text patterns failed for some searches during the beta. https://github.com/paperless-ngx/paperless-ngx/pull/13010
- 2026-08-05 (issue): "These work in 2.20.15 after the update the Saved Views can not be viewed." The hidden interface was the query language. The fix in September used a real parser for the old syntax and also found searches that silently returned fewer results. https://github.com/paperless-ngx/paperless-ngx/issues/13568

## immich-app/immich
Immich, a self-hosted photo application with a TypeScript server. It replaced its database library, TypeORM, with Kysely. License: AGPL-3.0.

**Limits of this example:** Both libraries were in the server for about half a year. Users who skipped the versions in between must install one of them first. The author of the first step says that there may be regressions. For another library, the project preferred one large change.

**Code and documents:**
- In the overlap, the server finishes the old library's migrations if its table exists, then runs the new library's migrations. https://github.com/immich-app/immich/blob/160bb492a2ae/server/src/repositories/database.repository.ts#L204-L227
- On an existing database the first new migration does nothing if the old ones are complete, and stops with an error if they are not. https://github.com/immich-app/immich/blob/160bb492a2ae/server/src/schema/migrations/1744910873969-InitialMigration.ts#L11-L25

**What the authors wrote** (the part after the quote is our reading):
- 2024-09-23 (pull request, merged): "Other repositories as well as dev tooling will be migrated in later PRs to limit the scope of this one." Three data access classes came first. Most of the others followed in separate pull requests, many of them in January 2025. Method signatures mostly stayed the same. https://github.com/immich-app/immich/pull/12857
- 2025-04-17 (pull request, merged): "The initial migration was validated by comparing the" The authors created one database with all old migrations and one with the new single migration, and compared the exported structure. This also showed a missing index. https://github.com/immich-app/immich/pull/17678
- 2025-07-28 (pull request, merged): "Remove the last usages of TypeORM, including all the old migrations." The old library left only after a range of releases that could upgrade every installation. The change was announced as breaking. https://github.com/immich-app/immich/pull/20366
- 2026-02-28 (pull request, merged): "the migration effort is signifcantly lower and less akward when done in one go" For an input checking library, a first partial attempt needed temporary code for both ways. The team then chose one change with separate commits. Small steps are not always cheaper. https://github.com/immich-app/immich/pull/26597

## n8n-io/n8n
n8n, a workflow automation application. It chose differently and still uses its own copy of TypeORM. License: Sustainable Use License (source available).

**Limits of this example:** This is not a finished replacement. The company now maintains a database library, and the pull request that switched to the fork gives no reason. The import rule has a list of exceptions and existing cases.

**Code and documents:**
- The library is now a package inside the application's repository. https://github.com/n8n-io/n8n/blob/91a7bacd9065/packages/@n8n/typeorm/package.json#L2-L5
- Other code should call methods named for a task and not see the library. https://github.com/n8n-io/n8n/blob/91a7bacd9065/packages/@n8n/db/AGENTS.md#L17-L20

**What the authors wrote** (the part after the quote is our reading):
- 2024-06-24 (pull request, merged): "Locking this down as it has been recently growing again." An earlier cleanup did not last without an automatic rule. https://github.com/n8n-io/n8n/pull/9840
- 2026-07-16 (pull request, merged): "makes the DB layer hard to swap" The first rule missed many uses, because of exceptions and other import paths. A list that may only become shorter replaced them. Our reading is that this keeps a later replacement possible. https://github.com/n8n-io/n8n/pull/34370

## Lessons
- Separate the version change, the new defaults and the new data formats. Discourse changed its cookie format over a year after its Rails 7.1 upgrade, and accepted the old format for almost another year.
- Set an end date for running two versions. Discourse kept its Ember switch for about three months.
- Look for hidden interfaces. In Paperless-ngx it was the search language in saved views, and in Immich it was the table of finished migrations.
- Give every stored format a version, and raise it when the library changes the meaning of the data and not only its shape.
- Expect to revert. Discourse needed several attempts for Rails 7.1, and each failed one was undone within two days.
- Use small steps when old and new can live together cheaply. If the temporary code costs more than the change, one well tested change with clear commits can be better, as Immich found.
- A fork buys time. Paperless-ngx left its fork after a few months, while n8n still maintains one.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/upgrade-a-framework-or-replace-a-dependency/
