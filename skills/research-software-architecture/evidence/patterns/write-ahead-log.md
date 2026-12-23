# Write-Ahead Log

Make a description of each change durable in an append-only log before changing the main data, so a crash can be repaired by replaying the log.

Also called: WAL, Redo Log, Commit Log

## Seen in these pages
- [Choose how application data reaches a warehouse for reports](../move-app-data-to-a-warehouse.md): Change data capture reads the log of the source database. If the reader is slow, the log grows on the source, so the page buffers changes in files.
- [Back up data and prove that you can restore it](../back-up-and-prove-you-can-restore.md): The database's own list of changes. Copying it all the time lets you restore to a minute just before a mistake, not only to last night.

## In a real project: prometheus/prometheus
Prometheus, a monitoring system with its own time series database.

- What it does: New samples are first written to a log on disk and then added to memory. After a crash the log is read again to rebuild the recent data that was only in memory.
- Limits: Commit writes to the log file but does not force it to disk each time, so a power failure can lose the last samples. That suits metrics, not payments.
- Commit writes the log first. If that fails, the samples are rolled back and not added. https://github.com/prometheus/prometheus/blob/3633f9285bfd/tsdb/head_append.go#L2023-L2026
- The forced write to disk happens when a log segment is full, not on every commit. https://github.com/prometheus/prometheus/blob/3633f9285bfd/tsdb/wlog/wlog.go#L550-L556
- 2026-11-26 (pull request, merged): "Another appender can commit samples for that series first, causing replay to drop them as unknown references." Order inside the log matters too. A record must come after everything it refers to, or it is lost during recovery. https://github.com/prometheus/prometheus/pull/20565

## Problem
One logical change often touches several places on disk, and a crash can stop it halfway. The data is then partly old and partly new, and nothing shows which part is wrong. Forcing every changed page to disk before each reply is slow, because the pages are spread over the disk.

## How it works
Append one record for each change to a log, with a sequence number, a length and a checksum. Force the log to stable storage, and only then confirm the change. Write the changed main data to disk afterwards, at any time but never before its log record. After a crash, load the last snapshot and apply all later records in order. Replay skips records that the snapshot already contains, so running it twice gives the same state. An incomplete record at the end was never confirmed and is removed. Damage before a valid later record is corruption, and recovery stops there instead of guessing.

## Fits when
- Building a storage engine, broker, embedded database or stateful service that owns its files
- In-memory state must survive a restart, and saving all of it for each change is too slow

## Leave it out when
- A database or SQLite can hold the data. It already has a tested log, and its transactions are simpler than your own
- Saving a small file rarely; write a temporary file, flush it, rename it and flush the directory
- The state can be rebuilt from its source, as with a cache
- The history has a business meaning; use event-sourcing or audit-log. A write-ahead log is deleted after checkpoints

## Costs
- Data is written at least twice
- Checkpoint and recovery code runs rarely and fails quietly
- The log on one disk does not protect against losing that disk

## Instead of it
- [Checkpointing](checkpointing.md): Saving the whole state at intervals is simpler when the work since the last save can be repeated or lost.

## Often used together in the pages
[Read Replica](read-replica.md), [Streaming Pipeline](streaming-pipeline.md), [Change Data Capture (CDC)](change-data-capture.md), [Checkpointing](checkpointing.md), [Data Warehouse](data-warehouse.md), [Denormalization](denormalization.md)
