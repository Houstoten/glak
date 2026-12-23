# Orphan Cleanup

Find stored things that no live record needs, such as abandoned uploads, and delete them without ever deleting something that is still being created or used.

Also called: Orphan Garbage Collection, Abandoned Resource Cleanup, Orphan Sweeper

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
