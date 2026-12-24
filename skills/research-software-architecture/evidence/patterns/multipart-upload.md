# Multipart Upload

Send a large file as numbered parts that can be uploaded in parallel and repeated one by one, then join them into one object with a single final request.

Also called: Chunked Upload, Resumable Upload in Parts

## Seen in these pages
- [Convert uploaded videos and deliver them](../convert-and-deliver-video.md): Sends a file in parts, so that a lost connection does not restart the whole upload.
- [Let users upload large files straight to object storage](../upload-large-files-directly-to-storage.md): Splits a very large file into parts, so that only a failed part is sent again.

## Problem
One request for a large file must succeed from the first byte to the last. On a weak connection it may never finish, because each break starts the whole file again, and a single stream often cannot use all available bandwidth. Storage services also limit the size of one request.

## How it works
Open an upload session at the storage service and save its upload ID with the object key and the planned part size. Cut the file at fixed offsets, so part n always holds the same bytes. Upload parts in any order with limited parallelism; to repeat a part, send it again with the same number. Record the number and the ETag or checksum returned for each part. When every expected part is recorded, send one complete request with the full ordered list. The object appears only then, so readers never see half a file. If the response is lost, look at the object before deciding that the upload failed.

## Fits when
- Files are about 100 MB or larger, or larger than the limit for a single request
- Clients are on mobile or unstable networks

## Leave it out when
- Files are small; a single PUT is one request, appears in one step and is simple to retry
- An SDK transfer manager runs on a trusted server; it already does this, so only set part size, parallelism and the clean-up rule
- The storage service offers its own resumable session with one URL, and parallel parts are not needed

## Costs
- Several kinds of request, plus saved state between them
- Abandoned parts cost money and do not appear in a normal object listing
- The object's ETag is not a hash of the file

## Instead of it
- [Direct-to-Storage Upload](direct-to-storage-upload.md): The application server should not carry the file.

## Needs
- [Orphan Cleanup](orphan-cleanup.md): Parts of a stopped upload cost money until they are removed.

## Special form of
- [Checkpointing](checkpointing.md): Each finished part does not have to be sent again.

## Often used together in the pages
[Orphan Cleanup](orphan-cleanup.md), [Direct-to-Storage Upload](direct-to-storage-upload.md), [Idempotent Operations](idempotent-operations.md), [Task Queues](task-queues.md), [Fan-Out / Fan-In](fan-out-fan-in.md), [Process Isolation](process-isolation.md)
