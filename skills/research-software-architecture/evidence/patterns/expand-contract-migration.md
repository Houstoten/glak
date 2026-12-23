# Expand-Contract Migration

Change a schema or shared interface without downtime by adding the new form, moving data and callers to it, and removing the old form only when nothing uses it.

Also called: Key Rotation With Overlap, Parallel Change, Expand and Contract, Zero-Downtime Schema Migration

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
