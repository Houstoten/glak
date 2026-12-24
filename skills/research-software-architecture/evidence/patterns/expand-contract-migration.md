# Expand-Contract Migration

Change a schema or shared interface without downtime by adding the new form, moving data and callers to it, and removing the old form only when nothing uses it.

Also called: Key Rotation With Overlap, Parallel Change, Expand and Contract, Zero-Downtime Schema Migration

## Seen in these pages
- [Choose ids for records](../choose-record-ids.md): Moves from one id type to another in steps. Both ids exist until every reader uses the new one.
- [Merge duplicated code or leave the copies](../merge-or-keep-duplicated-code.md): Moves stored data out of a shared model in steps, while old records can still be read.
- [Keep related projects in one repository, or in several](../one-repository-or-several.md): Changes something shared across several repositories in safe steps. Add the new form, move each user, then remove the old form.
- [Share one database, or let each part own its data](../share-a-database-or-own-the-data.md): Moves tables while old and new code run together.
- [Choose how to organise the code of a game](../structure-a-game.md): Changes the save format in small steps, so that saves of players still load.
- [Build and release software through a fast and safe pipeline](../build-a-deploy-pipeline.md): Splits a breaking database change into several releases, so that the previous version keeps working and can be brought back.
- [Change a public API without breaking the programs that use it](../change-a-public-api-without-breaking-clients.md): Sets the order of work. Add the new form, move the clients, and only then remove the old form.
- [Keep a copy of your data in another team's or company's system up to date](../keep-a-copy-in-another-system-up-to-date.md): Orders a format change so that old and new releases work together.
- [Manage settings for development, test and production](../manage-configuration-across-environments.md): Renames or removes a setting in steps, so old and new versions of the application both work during a deploy.
- [Remove code, jobs, endpoints and columns that look unused](../remove-code-that-looks-unused.md): Needed for every column or table. First no running code reads or writes it, then it is dropped in a later release.
- [Roll out features gradually](../roll-out-features-gradually.md): Keeps stored data readable by both code paths when the new path changes what is written, so turning the flag off stays safe.
- [Sell in more countries, currencies and languages](../sell-in-more-countries.md): Adds currency and market to existing prices and orders in small steps, with the old country as the first value.
- [Store secrets outside the code and change them without downtime](../store-and-rotate-secrets.md): Orders the change. First accept old and new, then use only the new one, then remove the old one.
- [Upgrade a major framework version or replace a dead dependency](../upgrade-a-framework-or-replace-a-dependency.md): Required when the library writes data that outlives a release, such as cookies, cache entries, queued jobs or files. First read both formats, then write the new one, then stop reading the old one.
- [Change a live database schema without stopping the application](../zero-downtime-schema-change.md): Split the change into add, migrate and remove steps, each compatible with every application version that may still be running.

## Problem
During a rolling deployment, old and new application versions use the same database. Renaming or dropping a column, changing its type or adding a required one in a single step breaks whichever version does not match. Some of these changes also scan or rewrite the table while holding a lock that blocks traffic.

## How it works
Split the change into releases that each work with the version before and after. Expand by adding the new structure in a form old code can ignore. Migrate by deploying code that writes both forms while still reading the old one; once every running instance does so, copy existing data in small batches, compare the two forms, and switch reads. Keep writing both until going back is no longer needed. Contract by stopping writes to the old form and, in a later release, removing it. The order matters.

## Fits when
- Old and new application versions run against the same database during a deployment
- A column or table is renamed, split, merged, retyped or made required on a live system
- The table is too large to rewrite or scan inside an acceptable lock time
- An event or API contract changes while consumers upgrade on their own schedule

## Leave it out when
- The change only adds something old code ignores, such as a nullable column; the expand step is the whole change
- A maintenance window is acceptable and the full change was timed on production-sized data
- The product has no live data or users yet

## Costs
- One logical change takes several releases and someone must finish it
- Double writes add load and a new way for data to diverge
- Unfinished migrations leave duplicate columns and branches that later developers misread
- Consumers outside the application, such as reports and exports, must be found and moved too

## Instead of it
- [API Versioning](api-versioning.md): Old and new clients must be served for a long time.

## Often used together in the pages
[Feature Toggle](feature-toggle.md), [Architecture Fitness Function](architecture-fitness-function.md), [Structured Logging](structured-logging.md), [Canary Deployment](canary-deployment.md), [Secrets Management](secrets-management.md), [Metrics Collection](metrics-collection.md)
