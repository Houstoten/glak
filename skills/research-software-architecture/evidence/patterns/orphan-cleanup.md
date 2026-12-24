# Orphan Cleanup

Find stored things that no live record needs, such as abandoned uploads, and delete them without ever deleting something that is still being created or used.

Also called: Orphan Garbage Collection, Abandoned Resource Cleanup, Orphan Sweeper

## Seen in these pages
- [Back up data and prove that you can restore it](../back-up-and-prove-you-can-restore.md): After a restore, finds files without a database row and rows without a file. Its delay before deleting files must be longer than the age of the oldest backup you may restore. After a restore it must only report, because files uploaded since the backup have no row either.
- [Convert uploaded videos and deliver them](../convert-and-deliver-video.md): Removes unfinished uploads, temporary parts, and files of deleted videos.
- [Delete everything about a user or customer, in every store, and be able to show it](../delete-a-users-data-completely.md): Finds rows and files whose owner no longer exists, for example those left by an older version of the deletion code.
- [Import a large file from a user in the background and report the bad rows](../import-a-large-file-from-a-user.md): Deletes old files, staged rows and imports that nobody confirmed. They often hold personal data.
- [Take in a stream of events and count each one once, even after crashes and resends](../ingest-events-without-double-counting.md): Removes output files that were written but never published. It checks first that they are not in use.
- [Let users upload large files straight to object storage](../upload-large-files-directly-to-storage.md): Deletes objects and unfinished parts that never became a ready file, after the signed URL has expired and running transfers had time to end.

## Problem
Data and its record often live in different systems, such as a file in object storage and a row in a database. No transaction covers both. A client leaves, a process crashes between two steps, or a delete fails halfway, and an object remains that nothing refers to. Users see nothing, but cost grows and private data stays longer than promised.

## How it works
Save a pending record with an expiry time before creating the external object, so that most orphans can be found by a query. Treat something as an orphan only if no record needs it and it is older than the longest legal creation, plus a margin. Then claim before deleting: change the record from pending to deleting with one conditional update. The normal finish step uses the same condition, so only one of the two can win. Delete the external object, treat "not found" as success, and only then mark the record as deleted. A crash leaves a "deleting" record that the next run repeats.

## Fits when
- A resource is created outside the database transaction that records it, such as files, cloud resources or search documents
- Users can leave a process halfway, as with uploads and drafts

## Leave it out when
- Both sides are in one database; use a transaction and a foreign key with cascade
- Everything in one area is temporary; a storage lifecycle or TTL rule by age is enough
- Many records share one object; count or mark references as described in content-addressable-storage

## Costs
- A background job with the right to delete is itself a risk
- Orphans remain until the wait has passed
- Every new kind of reference must be added to the check, or used data is deleted

## Instead of it
- [Soft Delete](soft-delete.md): People delete things and may want them back.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Retry](retry.md), [Direct-to-Storage Upload](direct-to-storage-upload.md), [Task Queues](task-queues.md), [Checkpointing](checkpointing.md), [Dead Letter Queue](dead-letter-queue.md)
