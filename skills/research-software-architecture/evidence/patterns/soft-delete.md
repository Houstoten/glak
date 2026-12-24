# Soft Delete

Mark database records as logically deleted via a flag or timestamp instead of physically removing them, preserving data for recovery, auditing, and referential integrity.

Also called: Logical Delete, Logical Deletion, Soft Deletion, Tombstone Flag

## Seen in these pages
- [Back up data and prove that you can restore it](../back-up-and-prove-you-can-restore.md): Marks a row as deleted and keeps it for some time. This solves the most common request, one record deleted by mistake, without a restore.
- [Delete everything about a user or customer, in every store, and be able to show it](../delete-a-users-data-completely.md): Marks the account as deleted at once, so it cannot sign in, be shown or receive new data while the real deletion runs. It is only the first step. Needed when the person may change their mind, or when the deletion takes long. Tell them the final date.
- [Let several people edit the same document at the same time](../edit-one-document-together.md): Keeps a marker for a deleted item, so that an older copy from another device does not bring it back.
- [Keep a copy of your data in another team's or company's system up to date](../keep-a-copy-in-another-system-up-to-date.md): Keeps the id and version of a deleted record until the delete is confirmed.
- [Keep an application usable without a connection and send the changes later](../work-offline-and-sync-later.md): Keeps a mark for each deleted record until the deletion has reached the server and the other devices.

## Problem
Physical deletion of database records is irreversible without costly backup restoration procedures. Foreign key relationships referencing deleted rows break or cascade uncontrollably, damaging referential integrity across the schema. Audit trails lose critical historical context when underlying records cease to exist.

## How it works
Instead of executing DELETE statements, the system marks records as deleted by setting a flag column (is_deleted boolean) or a nullable timestamp column (deleted_at). All application queries are modified to exclude records where the deletion marker is set — either explicitly in WHERE clauses, through ORM global query filters, database views with INSTEAD OF DELETE triggers, or a repository-layer abstraction that centralizes the filter predicate. Restoration requires only an UPDATE that clears the marker.

## Fits when
- Regulatory environments mandating data retention periods in finance, healthcare, or legal domains
- Applications requiring user-facing undo, trash, or archive functionality
- Systems with complex foreign key graphs where cascade physical deletion is dangerous or unpredictable
- Audit-heavy domains needing historical record preservation beyond the active data lifecycle

## Leave it out when
- Strict GDPR right-to-erasure scenarios where soft delete alone cannot satisfy permanent removal obligations
- Write-heavy tables where the majority of rows eventually become soft-deleted causing severe index bloat
- Simple CRUD applications with minimal recovery requirements and no regulatory retention mandates
- Systems already using event sourcing or temporal tables for complete historical tracking

## Costs
- Accumulates inactive records that bloat table and index sizes, increasing storage costs and backup duration
- Degrades query performance when indexes include deleted rows, forcing key lookups on covering indexes
- Unique constraints conflict with soft-deleted rows unless partial or filtered indexes are configured
- Every query must include the deletion filter predicate — omitting it exposes deleted data as application bugs

## Instead of it
- [Orphan Cleanup](orphan-cleanup.md): Leftovers come from work that stopped halfway.
- [Event Sourcing](event-sourcing.md): Store all changes to application state as an immutable, append-only sequence of domain events, enabling full state reconstruction, temporal queries, and a complete audit trail.

## Often used together in the pages
[Retry](retry.md), [Reconciliation](reconciliation.md), [Idempotent Operations](idempotent-operations.md), [Outbox Pattern](outbox.md), [Orphan Cleanup](orphan-cleanup.md), [Checkpointing](checkpointing.md)
