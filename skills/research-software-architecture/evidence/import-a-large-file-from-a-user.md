# Import a large file from a user in the background and report the bad rows

Take a large file such as a CSV or an export from a user, load it outside the request, and tell the user which rows failed and why. A deploy or a crash in the middle must not lose rows, load them twice or leave the import stuck.

## In short

**Usual way:** The common simple way is to limit the file size, show a preview, ask for confirmation, and load everything in one transaction, so that one bad row changes nothing. A popular Django import library has the preview, the confirmation and the single transaction by default. We found no survey, so how common it is elsewhere is our judgement. You need a background job with a state for each row when real files take longer than one request, or when users expect good rows to be kept.

**Simpler option:** Set a small limit on size and rows. Check the whole file in the request, and load it in one transaction. If any row is bad, change nothing and return the row numbers with the reasons. Move to a background import when real files no longer fit in one request.

**Too much when:** The file has at most a few hundred rows and loads within one request and one transaction. Accept or reject it as a whole. A developer loads the file once. A script that is safe to run again is enough.

**Traps:**
- **The user's request does not wait for the rows to be loaded.** The browser shows a timeout, and the user uploads the same file again while the first load still runs.
- **A file with a broken format changes no real data.** etl. An error near the end of the file leaves half of the contacts imported, and the user cannot tell which half.
- **A restart continues with the rows that are left.** checkpointing. After a deploy the import starts again from the first row, or silently skips the rows that were in progress.
- **Loading the same row twice has the same effect as loading it once.** The user finds every contact from the interrupted batch twice.

**Try first:** Import 10,000 rows and kill the worker at about half. Start it again and continue the import. Expect: The import finishes, every row is counted once, and there are no duplicate records.

**Sources:**
- django-import-export documentation, admin integration: "By default, import is a two step process, though it can be configured to be a single step process" https://django-import-export.readthedocs.io/en/latest/admin_integration.html
- HubSpot, a large customer management product, 2023: Each row of a file became messages for background workers. Rows that named the same company had to wait for each other, so one file with many repeats blocked the imports of all customers. They now write a repeated company once. One file of 500,000 rows took under 10 minutes instead of several hours. https://product.hubspot.com/blog/improving-performance-import-pipeline
- chatwoot/chatwoot: Rows are copied to a staging table in batches of 1,000, each with its row number as identity. Repeating this step adds only what is missing. https://github.com/chatwoot/chatwoot/blob/be0edf5b3306/app/jobs/data_imports/csv/preparation_job.rb#L26-L56
- mastodon/mastodon: The import and all its rows are saved in one transaction, in a state that waits for the user. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/models/form/import.rb#L72-L86
- medusajs/medusa: The file is read as a stream. A chunk ends after about 1,000 rows, but never between two rows of the same product. https://github.com/medusajs/medusa/blob/d75885d65c28/packages/core/core-flows/src/product/steps/normalize-products-to-chunks.ts#L124-L165

## Fits when
- The file can hold more rows than one web request can safely process.
- People make these files by hand or export them from another product, so some rows will be wrong.
- Loading a row changes real data, such as contacts, products or follows, and a second load would do harm.

## Too much when
- The file has at most a few hundred rows and loads within one request and one transaction. Accept or reject it as a whole.
- A developer loads the file once. A script that is safe to run again is enough.
- Another system sends the data all the time. Use the ingest-events-without-double-counting composition.

## Simpler option
Set a small limit on size and rows. Check the whole file in the request, and load it in one transaction. If any row is bad, change nothing and return the row numbers with the reasons. Move to a background import when real files no longer fit in one request.

## What most teams do
The common simple way is to limit the file size, show a preview, ask for confirmation, and load everything in one transaction, so that one bad row changes nothing. A popular Django import library has the preview, the confirmation and the single transaction by default. We found no survey, so how common it is elsewhere is our judgement. You need a background job with a state for each row when real files take longer than one request, or when users expect good rows to be kept.

**The examples below:** None of the examples does it all in one request. Medusa is closest in one way, because one bad row rejects the file before loading. Chatwoot and Mastodon keep the state of each row because their users import many contacts or follows.
- django-import-export documentation, admin integration (official docs): "By default, import is a two step process, though it can be configured to be a single step process" Preview and then confirm is the default flow of a widely used import library. https://django-import-export.readthedocs.io/en/latest/admin_integration.html
- django-import-export documentation, settings (official docs): "Using transactions makes imports safer as a failure during import won't import only part of the data set." The library loads the file as one unit by default, so a failure leaves no partial import. https://django-import-export.readthedocs.io/en/latest/installation.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **HubSpot, a large customer management product, 2023:** Each row of a file became messages for background workers. Rows that named the same company had to wait for each other, so one file with many repeats blocked the imports of all customers. They now write a repeated company once. One file of 500,000 rows took under 10 minutes instead of several hours. "we eliminated the bottleneck for other customers so they no longer needed to wait several hours for this edge case import to finish" **For you:** Test with a file in which one value repeats in every row. Make sure that one customer's file cannot hold up the others. https://product.hubspot.com/blog/improving-performance-import-pipeline
- **GoSquared, a small analytics and customer data product, 2017:** Customers could upload a file, but at first the team loaded each one by hand. They learned which sizes, separators and text encodings really arrive and what makes an import fail. Then they built a background job for it, with an email at the end. "we decided to manually undertake the importing process ourselves" **For you:** Before you build the import, load the first real files yourself. This shows which checks you need. https://www.gosquared.com/blog/csv-import
- **Lior Harel, a founder, about the import at his earlier company, 2025:** The first version made too many wrong imports and was written again from the start. The second got a preview that shows how many records will be changed and created. Undoing an import was very hard, because new records had already started other automatic work. "We thought it was going to take one engineering month, but it ended up taking one engineering year (at least)" **For you:** Show a preview before anything is saved, because undo is harder than it looks. Treat the time as a warning, not as a measure for your project. The author sells something here: The interview is on the site of OneSchema, which sells a ready-made file importer. https://www.oneschema.co/blog/building-csv-importer-lessons-learned

## Patterns in it
- [Task Queues](patterns/task-queues.md): Runs the import outside the request, in small batches, so that a deploy interrupts seconds of work and not hours.
- [ETL (Extract-Transform-Load)](patterns/etl.md): Separates reading, checking and loading. Rows are first copied to a staging table or to chunk files, and real data changes only after the file format was checked.
- [Finite State Machine](patterns/finite-state-machine.md): Names the states of the import, such as waiting for confirmation, running, finished, finished with errors and failed, and the state of each row.
- [Checkpointing](patterns/checkpointing.md): Saves the result of each row or batch in the same transaction as the data it changed, so a restart continues with the rows that are left.
- [Idempotent Operations](patterns/idempotent-operations.md): Gives each row a fixed identity, such as import id and row number, and matches existing records by a natural key, so a repeated step changes nothing.
- [Dead Letter Queue](patterns/dead-letter-queue.md): Keeps each rejected row with its number, its original values and the reason. The user downloads these rows, corrects them and imports only them. A "failed" status in the staging table is enough.
- [Heartbeat and Lease](patterns/heartbeat-lease.md): Records when the import last made progress, so an import whose worker died can be found and continued.
- [Fencing Token](patterns/fencing-token.md) (optional): Gives each run a new id and ignores jobs from an older run. Needed when a person or a timer can restart an import whose old job may still be alive.
- [Retry](patterns/retry.md) (optional): Repeats a row or batch after a temporary fault, such as a lost connection. A row with wrong data is not retried.
- [Direct-to-Storage Upload](patterns/direct-to-storage-upload.md) (optional): Sends the file from the browser to object storage, so large uploads do not occupy the web servers.
- [Orphan Cleanup](patterns/orphan-cleanup.md) (optional): Deletes old files, staged rows and imports that nobody confirmed. They often hold personal data.
- [Input Validation](patterns/input-validation.md): Checks size, columns and each row of a file before real data is changed.

## Related pages
- [Convert uploaded videos and deliver them](convert-and-deliver-video.md)
- [Run background jobs with retries](background-jobs-with-retries.md)
- [Accept webhooks from another company without losing, faking or repeating them](receive-webhooks-safely.md)
- [Let users upload large files straight to object storage](upload-large-files-directly-to-storage.md)

## How it fits together
Our summary, not evidence.
1. Check permission, file size and type. If the browser uploaded the file to storage, also check that the file name it sends belongs to this user. Store the file, create an import record, and return its id at once.
2. A background job reads the file as a stream. It checks the encoding, the column names and the row limit, and copies the rows in batches to staging with their row numbers.
3. If the file cannot be read as a whole, mark the import failed with one clear reason. No real data has changed yet.
4. Show a summary with the number of rows and, if the import can replace or delete data, what it will do. Wait for confirmation.
5. A job takes the next small batch of pending rows. For each row, open one transaction. In it, lock the import, stop if it was cancelled or belongs to a newer run, check the row, write the real record and mark the row done.
6. If a row is wrong, mark it failed with the reason and go on. If the fault is temporary, leave the row pending and retry it a limited number of times. After the last attempt, mark it failed too, or the import never ends.
7. Update the progress time and the counts, then queue the next batch.
8. When no row is pending, build a file with the failed rows and their reasons, escape values that a spreadsheet would run as a formula, set the final state, and notify the user.
9. On a schedule, find imports without recent progress that are not waiting for confirmation. Give each a new run id and continue from the step where it stopped. This also finds an import whose job was never queued.
10. Delete the file and the staged rows after a stated time.

## What must stay true
- **The user's request does not wait for the rows to be loaded.** The browser shows a timeout, and the user uploads the same file again while the first load still runs.
- **A file with a broken format changes no real data.** etl. An error near the end of the file leaves half of the contacts imported, and the user cannot tell which half.
- **A restart continues with the rows that are left.** checkpointing. After a deploy the import starts again from the first row, or silently skips the rows that were in progress.
- **Loading the same row twice has the same effect as loading it once.** The user finds every contact from the interrupted batch twice.
- **Every row ends as loaded or as rejected with a reason, and the two counts add up to the total.** The user sees "2 rows failed" and cannot find out which ones or why.
- **An import always reaches a final state, even if its worker dies.** The page shows "in progress" for days, and the list of failures never becomes available.
- **A job from an old run cannot write after the import was restarted or cancelled.** The user cancels an import, and new records keep appearing.

## Tests worth having
- **Worker killed in the middle:** Import 10,000 rows and kill the worker at about half. Start it again and continue the import. Expect: The import finishes, every row is counted once, and there are no duplicate records.
- **Crash between the write and the mark:** Stop the process after the real record is written and before the row is marked done. Expect: Both changes are undone together, or the repeated row finds the existing record. The counts still add up to the total.
- **Some bad rows:** Import 100 rows, of which 3 have an invalid email. Expect: 97 rows are loaded. The download has 3 rows with their original values and reasons, and imports cleanly after correction.
- **Broken file:** Upload a file with a quoting error in its last line. Expect: The import fails with a message that names the problem, and no real record was changed.
- **File from a spreadsheet program:** Import a CSV that starts with a UTF-8 byte order mark. Expect: The first column is recognised.
- **Row that always crashes:** Make the code raise an unexpected error for one row until its retries are used up. Expect: The row is counted as failed and the import still reaches a final state.
- **Same row twice:** Import a file in which one row appears twice. Expect: One record exists, both rows are counted, and the import reaches a final state.
- **Old job wakes up:** Pause a batch job, restart the import, let the new run finish, then resume the old job. Expect: The old job writes nothing and does not change the final state.
- **Memory:** Import the largest allowed file while measuring the memory of the worker. Expect: Memory stays about the same as for a file one tenth of the size.

## chatwoot/chatwoot
Open-source customer support platform, written in Ruby on Rails. The example is the import of contacts from a CSV file. License: MIT, except for the parts marked otherwise.

**Limits of this example:** We found no scheduled job that continues a stopped import. After 15 minutes without progress the import counts as stalled, and a person has to resume it. The file is uploaded through the web application. We found no confirmation step on the server: the job goes on to load the rows as soon as the file was read. One record with too many values rejects the whole file, not just that record. The email is sent before the note that it was sent is saved, so a crash between the two can send it twice. This version is only weeks old at the linked commit.

**Code and documents:**
- Rows are copied to a staging table in batches of 1,000, each with its row number as identity. Repeating this step adds only what is missing. https://github.com/chatwoot/chatwoot/blob/be0edf5b3306/app/jobs/data_imports/csv/preparation_job.rb#L26-L56
- The contact and the "imported" mark are saved in one transaction. A row with wrong data is marked as rejected, and the import goes on. https://github.com/chatwoot/chatwoot/blob/be0edf5b3306/app/services/data_imports/csv/importer.rb#L82-L100
- Work happens under a lock and only if the import is still active and the job belongs to the current run. https://github.com/chatwoot/chatwoot/blob/be0edf5b3306/app/services/data_imports/run_state.rb#L7-L18
- Failed rows are written to a new CSV with their original values and an added column for the error. https://github.com/chatwoot/chatwoot/blob/be0edf5b3306/app/services/data_imports/csv/rejected_rows_exporter.rb#L6-L18
- Only a stalled import can be resumed this way. It gets a new run id, so jobs of the old run no longer count. https://github.com/chatwoot/chatwoot/blob/be0edf5b3306/app/services/data_imports/retry_service.rb#L9-L21
- Values in the download are escaped so that a spreadsheet does not run them as formulas. The import removes the escape when the corrected file comes back. https://github.com/chatwoot/chatwoot/blob/be0edf5b3306/app/services/data_imports/csv/rejected_rows_format.rb#L5-L34

**What the authors wrote** (the part after the quote is our reading):
- 2023-10-04 (pull request, merged): "race conditions with job executions and active storage file uploading" The import job could start before the file was fully stored. The authors added a delay and retries. In our view, queueing the job only after the file is stored removes the race itself. https://github.com/chatwoot/chatwoot/pull/8039
- 2024-01-15 (pull request, merged): "The primary cause of this issue is when someone tries to upload an invalid CSV file." The authors counted 56 incidents. Before this, a broken file was an error for the developers. Afterwards the customer got an email about it. https://github.com/chatwoot/chatwoot/pull/8706
- 2026-04-21 (pull request, merged): "If a CSV file containing a BOM is imported, the first header key is prefixed with `\uFEFF`" Invisible bytes at the start of a file made the first column unknown. Files from real users need such cases in the tests. https://github.com/chatwoot/chatwoot/pull/14126
- 2026-11-04 (pull request, merged): "ignore stale workers when starting or finishing a run" Restarting an import is only safe if the old job can no longer write. The shared code applies this to imports from other products as well as to CSV files. https://github.com/chatwoot/chatwoot/pull/16541
- 2026-11-04 (pull request, merged): "stage and validate the file before contact writes start" The older job built all contacts in memory. The new one keeps a record for every row. The text also says that resuming keeps successful rows. https://github.com/chatwoot/chatwoot/pull/16542

## mastodon/mastodon
Open-source social network server, written in Ruby on Rails. The example is the import of follows, blocks, lists and bookmarks. License: AGPL-3.0.

**Limits of this example:** The file is parsed inside the web request, which is possible because it is limited to 20 MB and 20,000 rows. The job that starts the import is not retried. If it raises an error, the import is marked finished although rows may be left. We found no code that continues an import whose starting job was killed. Deleting a finished row and raising the counter are separate steps, so a crash between them can leave the count too low and the import unfinished. Rows are grouped by account before jobs are queued, but the total counts every row. From reading the code, we expect a file with the same account twice to stay unfinished. The download of failed rows has no column with the reason.

**Code and documents:**
- The import and all its rows are saved in one transaction, in a state that waits for the user. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/models/form/import.rb#L72-L86
- Background work starts only after the user confirms. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/controllers/settings/imports_controller.rb#L81-L85
- For most kinds of import, each row is its own job with 6 retries. A loaded row is deleted, a failed row stays, and a row that used up its retries still counts as processed. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/workers/import/row_worker.rb#L6-L32
- Many row jobs raise the counters at the same time. The import is finished when the processed count reaches the total. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/models/bulk_import.rb#L61-L69
- Imports that were never confirmed and old imports are deleted. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/lib/vacuum/imports_vacuum.rb#L11-L23

**What the authors wrote** (the part after the quote is our reading):
- 2022-11-18 (issue): "Imports can be a bit confusing, are error-prone, and do not currently provide any feedback." The reason for the rewrite was the user's view, not speed. The issue asks for a confirmation page, progress and a file with the failed rows. https://github.com/mastodon/mastodon/issues/21004
- 2022-11-18 (pull request, merged): "they are stored in the database immediately (as `BulkImport` and `BulkImportRow`), then database rows are removed as they are being processed" Before this, the file was stored and parsed later in a worker. The authors say that rows in the database allow better error handling and a list of failed rows. https://github.com/mastodon/mastodon/pull/21054
- 2023-08-07 (pull request, merged): "avoid the race condition by creating lists before the background process populate them" Row jobs that ran at the same time each created the same list. Things shared by many rows are now created once, before the rows. https://github.com/mastodon/mastodon/pull/26372
- 2023-10-01 (issue): "After more than 24 hours, the import is still "In progress"" The user could not get the list of failures, because it is offered only for finished imports. One uncounted row blocked the whole result. https://github.com/mastodon/mastodon/issues/27231
- 2023-10-02 (pull request, merged): "Fix import progress not updating on certain failures" The code that runs after the last retry looked up the wrong id, so the failed row was never counted. We read the detail from the change. https://github.com/mastodon/mastodon/pull/27247
- 2023-10-02 (issue, comment): "one where the generic failure path would fail to update the import's progress" A maintainer thinks that this is the cause. The same comment names a second one, duplicates in the file. https://github.com/mastodon/mastodon/issues/27231#issuecomment-1743080136

## medusajs/medusa
Open-source commerce platform, written in TypeScript. The example is the import of products from a CSV file. License: MIT, except for the parts marked otherwise.

**Limits of this example:** The file is read and checked before the request is answered, and only loading runs in the background. One invalid row stops the import before anything is loaded, so we found no list of all bad rows. All chunks are loaded in one step that keeps no record of finished chunks, and the chunk files are deleted even when it fails. We found no code that undoes earlier chunks, so after a failure in the middle their products stay and the user has to start again. The message about a failed import names the file but not the reason.

**Code and documents:**
- The file is read as a stream. A chunk ends after about 1,000 rows, but never between two rows of the same product. https://github.com/medusajs/medusa/blob/d75885d65c28/packages/core/core-flows/src/product/steps/normalize-products-to-chunks.ts#L124-L165
- When a row is invalid, the chunk files are removed and the error stops the import. https://github.com/medusajs/medusa/blob/d75885d65c28/packages/core/core-flows/src/product/steps/normalize-products-to-chunks.ts#L182-L193
- The import waits for confirmation for at most one hour. https://github.com/medusajs/medusa/blob/d75885d65c28/packages/core/core-flows/src/product/steps/wait-confirmation-product-import.ts#L11-L19
- Chunks are loaded one after another. Nothing records which ones are done, and all are deleted at the end. https://github.com/medusajs/medusa/blob/d75885d65c28/packages/core/core-flows/src/product/steps/process-import-chunks.ts#L19-L38

**What the authors wrote** (the part after the quote is our reading):
- 2025-04-30 (pull request, merged): "issues a signed URL to upload this file with either S3 or the local file provider" The browser sends the file to storage, and the import receives only its name. https://github.com/medusajs/medusa/pull/12328
- 2025-05-19 (pull request, merged): "we remove storing CSV contents within the workflow storage" The whole file used to be saved as input of the workflow. Now the workflow keeps only references to chunk files. https://github.com/medusajs/medusa/pull/12527
- 2025-05-22 (pull request, merged): "What if a user updates the CSV rows which are part of the already processed chunks? These changes will be ignored and they will never notice it." The authors discuss continuing after a second upload and list what could go wrong. The linked code does not continue. We add that continuing the same stored file avoids this problem, because that file does not change. https://github.com/medusajs/medusa/pull/12574
- 2026-06-01 (commit): "improve file resolution + invalid csv file handling" The file name comes from the browser. The import used to delete the file with that name; now it deletes only chunk files it made, and local storage refuses names outside its folder. We read this from the change. https://github.com/medusajs/medusa/commit/e1697b65ff73

## Lessons
- Give every row its own saved state. Chatwoot can continue, count and report because each row has a record. Medusa keeps only chunk files and has to start again.
- Save the row's result together with the data it changed (Chatwoot). When they are separate steps, a crash between them makes the counts wrong (Mastodon).
- Count a row that crashed as failed. In Mastodon, one uncounted row kept an import "in progress" and hid the list of failures.
- Create things that many rows share before the rows are loaded in parallel (Mastodon).
- Continue the stored file, not a new upload with the same name. The user may have changed the new one (Medusa).
- Return failed rows in the same format as the input, with the reason added, so the user can correct and import only them (Chatwoot).
- Decide what one bad row does. Medusa rejects the file, and Chatwoot and Mastodon go on without the row. Rejecting is simpler, but we would then report all bad rows at once.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/import-a-large-file-from-a-user/
