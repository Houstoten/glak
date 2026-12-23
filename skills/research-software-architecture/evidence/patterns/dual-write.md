# Dual Write

Keep an old and a new copy of the same data current during a migration by writing every change to both, while exactly one of them is authoritative.

Also called: Double Write, Write-Both Phase

## Problem
Data is moving to a new column, table or store while users keep changing it. A one-time copy is out of date as soon as it finishes. If only the new place receives changes after the switch, going back loses everything written since.

## How it works
Before copying old rows, make every writer write both copies. Name one copy authoritative: it decides whether the write succeeds, and users read it. In one database, write both in one transaction, so that they cannot differ through a crash. Across two stores no shared transaction exists. Commit the authoritative store first, then copy the accepted record, with its generated id and version, to the other store. The second store rejects a version older than the one it holds. Expect the second write to be lost sometimes, record what is not yet copied, and compare the stores before reads switch.

## Fits when
- A live migration to a new column, table or store where you control every writer
- Going back after the switch must keep the changes made since

## Leave it out when
- The second copy is permanent, such as a search index or cache; use outbox or change-data-capture
- You cannot change every writer; capture changes from the database log or with a trigger
- Writers can stop while the data is copied, or the new copy can be rebuilt cheaply
- The second action is an event, e-mail or payment and not a copy of the data; use outbox

## Costs
- Across two stores, differences are certain over time and need detection and repair
- One missed writer, such as a job, console or trigger, silently breaks the copy
