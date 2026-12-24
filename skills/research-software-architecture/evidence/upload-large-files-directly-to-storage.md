# Let users upload large files straight to object storage

Move large files from a user's device to object storage without passing the bytes through your application servers, and show a file in the product only after you have checked that it really arrived.

## In short

**Usual way:** Most teams send small files through the application with a size limit, and use a signed URL to object storage for large ones. Frameworks such as Rails have this built in, so an ordinary team uses the library and does not write the whole flow. We are fairly sure of this. You need uploads in parts at about 100 MB, and a separate checked copy when other people open files that you do not trust.

**Simpler option:** Accept the upload in the application with a strict size limit and stream it to storage. When that hits a limit, add one signed URL for a single file, a "pending" row, and a "finish" call that checks the stored object. Add uploads in parts last. Your framework may already have direct uploads, for example Rails Active Storage or a storage package for Django. Use that before you write your own.

**Too much when:** Files are a few megabytes and rare. A normal form upload is easier to secure. Every byte must be inspected before it is stored anywhere.

**Traps:**
- **The client can write only the one object that you approved, and only for a short time.** direct-to-storage-upload with a server-chosen key. A user overwrites another user's file, or a leaked URL works for months.
- **An unfinished or unchecked upload is never shown or used.** Users open a broken or half-uploaded file, or background jobs process it.
- **A repeated "start" or "finish" does not lose the file.** The network drops one response, the client retries, and the user sees "upload failed" for a file that arrived.
- **Every stored object belongs to a file or will be deleted.** Users see nothing, but abandoned uploads stay in the bucket and the storage bill grows.

**Try first:** Request a URL and call "finish" at once. Then upload the file and call "finish" again. Expect: The first call fails clearly and keeps the pending row. The second succeeds.

**Sources:**
- Rails Guides, Active Storage direct uploads: "Active Storage, with its included JavaScript library, supports uploading directly from the client to the cloud." https://guides.rubyonrails.org/active_storage_overview.html
- Frans Rosén, security researcher at Detectify, about real websites he tested, 2018: He found sites that signed a file path sent by the browser. With a changed path he could list or read all files in the bucket. One company kept every document and file in that bucket. https://labs.detectify.com/writeups/bypassing-and-exploiting-bucket-upload-policies-and-signed-urls/
- discourse/discourse: The server chooses a temporary key, signs it, and saves a row with the owner and declared size. https://github.com/discourse/discourse/blob/04ee4fa3b1b2/app/services/external_upload_manager.rb#L32-L52
- PostHog/posthog: The size limit is part of the signed permission, so storage itself refuses a larger file. https://github.com/PostHog/posthog/blob/91bf421c3992/products/error_tracking/backend/logic/symbol_sets.py#L110-L136
- gitlabhq/gitlabhq: The proxy receives a set of signed URLs for storing, completing, aborting and deleting one object. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/lib/object_storage/direct_upload.rb#L42-L64

## Fits when
- Files are larger than your gateway or web server accepts, or uploads keep web workers busy.
- You already use object storage that supports signed URLs, such as S3 or a compatible service.
- Uploads take long enough that connections will sometimes break.

## Too much when
- Files are a few megabytes and rare. A normal form upload is easier to secure.
- Every byte must be inspected before it is stored anywhere.
- The application runs on one server with a local disk.

## Simpler option
Accept the upload in the application with a strict size limit and stream it to storage. When that hits a limit, add one signed URL for a single file, a "pending" row, and a "finish" call that checks the stored object. Add uploads in parts last. Your framework may already have direct uploads, for example Rails Active Storage or a storage package for Django. Use that before you write your own.

## What most teams do
Most teams send small files through the application with a size limit, and use a signed URL to object storage for large ones. Frameworks such as Rails have this built in, so an ordinary team uses the library and does not write the whole flow. We are fairly sure of this. You need uploads in parts at about 100 MB, and a separate checked copy when other people open files that you do not trust.

**The examples below:** Discourse is closest to the usual way, because browsers send files to S3 with signed URLs. PostHog uploads from a build tool, and GitLab sends files through its own proxy, so both are special.
- Rails Guides, Active Storage direct uploads (official docs): "Active Storage, with its included JavaScript library, supports uploading directly from the client to the cloud." Direct upload is a ready part of a common framework and does not need to be built. https://guides.rubyonrails.org/active_storage_overview.html
- Amazon S3 User Guide, multipart upload (official docs): "It's a best practice to use multipart upload for objects that are 100 MB or larger instead of uploading them in a single operation." This gives the usual size at which uploads in parts begin. https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html
- Rails Guides, purging unattached uploads (official docs): "Using Direct Uploads can sometimes result in a file that uploads, but never attaches to a record. Consider purging unattached uploads." A scheduled clean-up of unused files is a normal part of this way. https://guides.rubyonrails.org/active_storage_overview.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Frans Rosén, security researcher at Detectify, about real websites he tested, 2018:** He found sites that signed a file path sent by the browser. With a changed path he could list or read all files in the bucket. One company kept every document and file in that bucket. "creating a signed URL should never be based on parameters by the user" **For you:** Let the server choose the full random path, and sign nothing that comes from the request. Check the signing of downloads as strictly as uploads. Use a bucket for uploads only, so that one mistake does not open everything. The author sells something here: Detectify sells security scanning. The article does not depend on it. https://labs.detectify.com/writeups/bypassing-and-exploiting-bucket-upload-policies-and-signed-urls/
- **GitLab, a platform for source code, installed by many customers on their own servers, 2016:** Their Ruby web server stops long requests, so large transfers failed. They did not send files directly to storage. A small separate program in Go, in front of the Ruby application, took over the slow transfers. It began as a weekend project and later handled most kinds of requests. "Both of these features depended on users uploading and downloading arbitrarily large files." **For you:** If customers install your product and may have no object storage, a small proxy for uploads can solve the same problem. If you already use object storage, signed URLs are less to run. https://about.gitlab.com/blog/a-brief-history-of-gitlab-workhorse/

Not found: A product company's own account of moving uploads to signed URLs, with results or regrets, and a first-hand report on storage costs from unfinished uploads. We found only tutorials and pages by sellers.

## Patterns in it
- [Direct-to-Storage Upload](patterns/direct-to-storage-upload.md): Gives the client a signed URL that can write one object, at a key chosen by the server, for a short time.
- [Finite State Machine](patterns/finite-state-machine.md): Saves the upload as pending before the URL is issued, and moves it to ready once, after the checks.
- [Idempotent Operations](patterns/idempotent-operations.md): Makes "start" and "finish" safe to repeat, so that a lost response does not lose or duplicate a file.
- [Orphan Cleanup](patterns/orphan-cleanup.md): Deletes objects and unfinished parts that never became a ready file, after the signed URL has expired and running transfers had time to end.
- [Rate Limiting](patterns/rate-limiting.md): Limits how many URLs and how much space one user can claim, because the bytes no longer pass through your servers.
- [Multipart Upload](patterns/multipart-upload.md) (optional): Splits a very large file into parts, so that only a failed part is sent again.
- [Task Queues](patterns/task-queues.md) (optional): Runs slow checks such as malware scanning and image processing after "finish", before the file is shown.
- [XSS Prevention](patterns/xss-prevention.md) (optional): Stops an uploaded HTML or SVG file from running as a page of your site. Needed when other people can open the files.
- [Image Optimization](patterns/image-optimization.md): Makes smaller versions in a background job after the upload has finished.

## Related pages
- [Convert uploaded videos and deliver them](convert-and-deliver-video.md)
- [Import a large file from a user in the background and report the bad rows](import-a-large-file-from-a-user.md)
- [Accept webhooks from another company without losing, faking or repeating them](receive-webhooks-safely.md)
- [Translate and dub video or audio](translate-and-dub-video-or-audio.md)

## How it fits together
Our summary, not evidence.
1. The client asks to upload and states the name, size, type and checksum.
2. Check the user's permission, quota and limits. Choose a random key in a temporary area, never the client's file name.
3. Save a pending row with the owner, key, expected size and expiry time. If the client repeats the same request, reuse its pending row.
4. Return a signed URL for that key only. Sign the exact size, or a maximum, so that storage refuses a larger body.
5. The client sends the file to storage, in parts if it is large, and repeats only what failed.
6. The client calls "finish" with the upload id. Find the row by id and owner.
7. Ask storage for the object's real size and checksum, and compare them with the pending row.
8. Copy exactly the version that you checked to a final key that the client cannot write. The signed URL still works, so the client could replace the temporary object. With parts, the part addresses stop working when the upload is completed, but a simple signed upload address does not.
9. Mark the row ready with a conditional update, then delete the temporary object. Return the same answer if "finish" is repeated. If other people can open the file, add a state "being checked" before ready: nobody may open it until the scan for malware has passed, and a scan that fails or never answers does not count as passed.
10. Do not trust the declared file type. Serve files from a separate domain, or force a download for types that a browser can run, such as HTML and SVG.
11. If the object is missing, keep the row pending so the client can retry. If it is too large, delete both.
12. A scheduled job first marks an expired row as deleted, only if it is still pending, so that it cannot race with "finish". Then it deletes the object and unfinished parts. Add a storage lifecycle rule as a second safety net.

## What must stay true
- **The client can write only the one object that you approved, and only for a short time.** direct-to-storage-upload with a server-chosen key. A user overwrites another user's file, or a leaked URL works for months.
- **An unfinished or unchecked upload is never shown or used.** Users open a broken or half-uploaded file, or background jobs process it.
- **A repeated "start" or "finish" does not lose the file.** The network drops one response, the client retries, and the user sees "upload failed" for a file that arrived.
- **Every stored object belongs to a file or will be deleted.** Users see nothing, but abandoned uploads stay in the bucket and the storage bill grows.
- **One user cannot fill the bucket or exhaust the signing endpoint.** A script requests thousands of URLs, and the owner finds out from the bill.

## Tests worth having
- **Finish without uploading:** Request a URL and call "finish" at once. Then upload the file and call "finish" again. Expect: The first call fails clearly and keeps the pending row. The second succeeds.
- **Lost response:** Let "finish" succeed on the server but drop the response, then repeat it. Expect: The client receives the same finished file, not an error or a second file.
- **Replace after the check:** Finish an upload, then send different bytes to the same signed URL before it expires. Expect: The file that users see does not change.
- **Two finishes at once:** Send the same "finish" request twice in parallel for a slow, large file. Expect: One file exists afterwards, and neither request deletes the object that the other is using.
- **Larger than declared:** Declare 1 MB and send 5 GB to the signed URL. Expect: Storage refuses it. If the storage type cannot, "finish" refuses it and the object is deleted.
- **Two clients, same content key:** Start the same upload from two build machines at the same time. Expect: Both can finish, and neither makes the other's URL useless.
- **Abandoned parts:** Upload three of ten parts and close the browser. Expect: The parts, the row and any object are gone after the expiry time plus one clean-up run.
- **Clean-up during a slow upload:** Run the clean-up job while a permitted upload is close to its time limit. Expect: The file is not deleted while its URL can still be used or a transfer that began in time is still running.
- **File that a browser can run:** Upload an HTML or SVG file that contains a script, declared as an image, then open its link. Expect: The browser downloads it or shows it on a separate domain. The script never runs on your own domain.
- **Another user's upload id:** Call "finish" with an id that belongs to someone else. Expect: The answer is "not found" and nothing changes.

## discourse/discourse
Open-source forum platform written in Ruby and JavaScript. Browsers can send files directly to S3. License: GPL-2.0-or-later.

**Limits of this example:** The signed request does not include the size, so storage accepts a larger body and only "finish" notices. The scheduled clean-up runs only if the operator's clean-up setting is on. It deletes only the database rows, so we read the code as leaving abandoned S3 objects to a bucket rule that the operator must add. "Finish" is not safe to repeat: after success the row is gone and a retry gets "not found". A second request that finds the row already in use enters the error path, which deletes the temporary object. Files of 100 MB or more skip the checksum comparison.

**Code and documents:**
- The server chooses a temporary key, signs it, and saves a row with the owner and declared size. https://github.com/discourse/discourse/blob/04ee4fa3b1b2/app/services/external_upload_manager.rb#L32-L52
- The stored size is compared with the declared size. On a mismatch the object is deleted and the user is blocked for some minutes. https://github.com/discourse/discourse/blob/04ee4fa3b1b2/app/services/external_upload_manager.rb#L109-L144
- Only keys in the temporary area can be completed. https://github.com/discourse/discourse/blob/04ee4fa3b1b2/lib/external_upload_helpers.rb#L378-L385
- URLs for parts are issued in small groups, with a rate limit and an owner check. https://github.com/discourse/discourse/blob/04ee4fa3b1b2/lib/external_upload_helpers.rb#L117-L154
- Old rows are removed by age and state. No storage call is made here. https://github.com/discourse/discourse/blob/04ee4fa3b1b2/app/models/external_upload_stub.rb#L19-L49

**What the authors wrote** (the part after the quote is our reading):
- 2021-07-27 (commit): "Only the user who made the stub can complete the external upload." The first version already had the main parts, a temporary key, a pending row with an owner, and a separate finish step. https://github.com/discourse/discourse/commit/b500949ef688
- 2021-08-24 (commit): "if the two do not match, we throw an error, delete the file on S3, and ban the user" Size checking arrived with uploads in parts. The declared size is a promise that must be checked afterwards. https://github.com/discourse/discourse/commit/d295a16dab99
- 2026-03-27 (commit): "(HTML, SVG, XML) could be served inline" Signed download links could show dangerous file types in the browser. The links now always say whether to show or download the file. A safe upload also needs a safe way to serve it. https://github.com/discourse/discourse/commit/95ac3a984d53
- 2026-06-30 (commit): "Regular users can route multipart uploads into the admin backup store" The upload type came from the client and selected the storage area. Permission has to be checked for the destination too. https://github.com/discourse/discourse/commit/1f1ded8dd361
- 2026-11-10 (commit): "Only use external upload stubs in the temporary upload folder" The authors do not describe the attack. We read it as making sure that "finish" can never move or delete a permanent object. https://github.com/discourse/discourse/commit/d1360425fb8d

## PostHog/posthog
Product analytics platform written in Python, TypeScript and Rust. Its command-line tool uploads source maps from build machines. License: MIT.

**Limits of this example:** The server confirms that the object exists and is not too large, but it saves the checksum sent by the client without calculating it. Files are limited to 100 MB, so there are no uploads in parts. The object is not moved, so its first key is also its final key. By our reading, the bytes can still be replaced after "finish" until the URL expires. Finishing twice is harmless while the row exists. Abandoned uploads are removed only by the general clean-up of files unused for 30 days. Code in the ee directory has a separate licence.

**Code and documents:**
- The size limit is part of the signed permission, so storage itself refuses a larger file. https://github.com/PostHog/posthog/blob/91bf421c3992/products/error_tracking/backend/logic/symbol_sets.py#L110-L136
- Repeating "start" reuses the pending key, and the content hash stays empty until "finish". https://github.com/PostHog/posthog/blob/91bf421c3992/products/error_tracking/backend/logic/symbol_sets.py#L376-L415
- The server asks storage about each object. A missing file keeps the pending row, and an oversized file removes it. https://github.com/PostHog/posthog/blob/91bf421c3992/products/error_tracking/backend/logic/symbol_sets.py#L673-L696
- The reader ignores rows whose upload is still in progress. https://github.com/PostHog/posthog/blob/91bf421c3992/rust/cymbal/src/core/symbolication/symbol_store/saving.rs#L516-L537
- Old unused rows are deleted in batches, then their stored objects. A failed storage deletion is only counted and logged, so an object can remain. https://github.com/PostHog/posthog/blob/91bf421c3992/products/error_tracking/backend/temporal/symbol_set_cleanup/activities.py#L157-L201

**What the authors wrote** (the part after the quote is our reading):
- 2025-06-16 (pull request, merged): "Uploading large symbol sets via the Django app is not possible because of max file sizes on our api gateway" A gateway limit forced the change. A few days earlier the project had tried larger form uploads through the application. https://github.com/PostHog/posthog/pull/33746
- 2025-07-08 (pull request, merged): "When users upload in bulk a lot of sourcemaps they hit a timeout on some presigned urls" The authors raised the lifetime to five minutes. We read this as URLs expiring while other files in the batch were still being sent. https://github.com/PostHog/posthog/pull/34707
- 2026-06-02 (pull request, merged): "The server currently deletes the pending symbol set during that failure path." Deleting the row when the file was missing made a retry look successful with nothing saved. Keep the row and reject unknown ids. https://github.com/PostHog/posthog/pull/61295
- 2026-09-25 (pull request, merged): "S3-compatible stores that do not implement it answer `501 NotImplemented`" Form-style signed uploads can carry a maximum size but are not supported everywhere. A signed PUT works more widely and needs the exact size. https://github.com/PostHog/posthog/pull/106848
- 2026-10-26 (pull request, merged): "Pending uploads keep their object key so another upload cannot invalidate an issued URL." Parallel builds shared files, and their uploads could block each other in the database (a deadlock) or collide on insert. Before this change each attempt also got a new key, which by our reading broke URLs already given to another machine. The fix locks rows in a fixed order, retries a few times and keeps the pending key. https://github.com/PostHog/posthog/pull/123545

## gitlabhq/gitlabhq
GitHub mirror of GitLab, a DevOps platform written in Ruby and Go. Development happens on gitlab.com. Most mirror commits after 2019 have only an automatic message, so the history below covers the first year. License: MIT.

**Limits of this example:** The signed URLs go to Workhorse, GitLab's own proxy, not to the user's browser. With some storage settings Workhorse uses its own storage credentials instead of these URLs. Bytes still pass through a GitLab server, but not through Ruby. The clean-up treats a pending upload as abandoned after three hours, while its signed URLs last a little over four, so by our reading a very slow upload could be removed. This tracking covers only uploads sent to their final key. Documentation and enterprise files have separate licences.

**Code and documents:**
- The proxy receives a set of signed URLs for storing, completing, aborting and deleting one object. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/lib/object_storage/direct_upload.rb#L42-L64
- An upload to a final key is recorded as pending before its URLs are created. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/app/uploaders/object_storage.rb#L261-L295
- A returned id must be a known pending upload or stay inside the temporary area. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/app/uploaders/object_storage.rb#L553-L569
- A scheduled service deletes the stored object and its pending record, within a time limit for each run. https://github.com/gitlabhq/gitlabhq/blob/d7b9a6176ab4/app/services/object_storage/delete_stale_direct_uploads_service.rb#L9-L33

**What the authors wrote** (the part after the quote is our reading):
- 2018-03-27 (commit): "Port LFS direct_upload from EE" Direct upload of large Git files existed in the enterprise edition and was copied to the open edition. The commit message gives no reason. https://github.com/gitlabhq/gitlabhq/commit/04c5e637f827
- 2018-06-04 (commit): "Support presigned multipart uploads" Neither the commit nor merge request 18855 on gitlab.com gives a reason. The code uses parts on AWS when the length is unknown, which a single signed PUT does not handle. https://github.com/gitlabhq/gitlabhq/commit/b8370c9f5584
- 2018-08-23 (commit): "if we change or remove that for some reason in Workhorse, this breaks the upload with a 403 Unauthorized" Signed headers are a contract. The server now sends the required headers together with the URL instead of relying on both sides to agree. https://github.com/gitlabhq/gitlabhq/commit/97cabfb65c04
- 2018-09-14 (commit): "the fog-aws storage driver was omitting the uploadId and partNumber query strings" Parts failed with an older signature type. Test signing against every storage service that you support. https://github.com/gitlabhq/gitlabhq/commit/244ed8adb3bc

## Lessons
- Save a pending record before issuing the URL. All three projects do this for at least some uploads. Clean-up can find only what was recorded.
- Put the size limit in the signature where storage supports it, and still check the real object at "finish" (PostHog, Discourse).
- Do not delete the pending record because the file is missing. The client may simply be early (PostHog).
- Choose the URL lifetime for the slowest whole batch, and start clean-up only after that time plus a margin for running transfers (PostHog, GitLab).
- Send the exact headers with the signed URL. Any difference gives a confusing 403 (GitLab).
- The upload destination and key are security decisions, and so is the way files are served. Discourse needed later fixes for all three.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/upload-large-files-directly-to-storage/
