# Soft Delete

Mark database records as logically deleted via a flag or timestamp instead of physically removing them, preserving data for recovery, auditing, and referential integrity.

Also called: Logical Delete, Logical Deletion, Soft Deletion, Tombstone Flag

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
