# Direct-to-Storage Upload

Let clients send file bytes straight to object storage with a short-lived, narrow permission, while the application keeps control of who may upload, what is accepted and when a file becomes usable.

Also called: Presigned URL Upload, Signed URL Upload, Valet Key Upload

## Seen in these pages
- [Convert uploaded videos and deliver them](../convert-and-deliver-video.md): Sends large uploads past the web server, straight to storage.
- [Import a large file from a user in the background and report the bad rows](../import-a-large-file-from-a-user.md): Sends the file from the browser to object storage, so large uploads do not occupy the web servers.
- [Translate and dub video or audio](../translate-and-dub-video-or-audio.md): Sends large files straight to storage, not through the application server.
- [Let users upload large files straight to object storage](../upload-large-files-directly-to-storage.md): Gives the client a signed URL that can write one object, at a key chosen by the server, for a short time.

## Problem
When uploads pass through the application, every byte is received and sent again. Large files hold connections and memory, hit the body and time limits of gateways and serverless functions, and make the API scale with file traffic.

## How it works
Split the upload into three steps. First, the client asks to upload; the application authenticates it, checks its rights, quota and declared size, creates a pending record, picks the object key itself, and returns a signed permission for that one key, for a few minutes, with the size and type fixed in the signature. Second, the client sends the bytes to a private quarantine area in storage. Third, a completion call or a storage event starts verification.

## Fits when
- Users upload photos, video, documents or datasets
- The API runs behind a gateway or on serverless functions with request size limits

## Leave it out when
- Files are small and rare
- Content must be checked or changed before it is stored anywhere
- The client is a trusted service with its own storage identity; give it a narrow role instead

## Costs
- More states to handle, including pending, rejected and abandoned uploads
- Files are not usable until verification has run
- Cross-origin and signature errors happen in the browser, unseen by the server

## Instead of it
- [Multipart Upload](multipart-upload.md): The file is so large that parts must be sent and repeated separately.

## Needs
- [Orphan Cleanup](orphan-cleanup.md): Uploads that are never finished stay in storage.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Task Queues](task-queues.md), [Orphan Cleanup](orphan-cleanup.md), [Heartbeat and Lease](heartbeat-lease.md), [Retry](retry.md), [Multipart Upload](multipart-upload.md)
