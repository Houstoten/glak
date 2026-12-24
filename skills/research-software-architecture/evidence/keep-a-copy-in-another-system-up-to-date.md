# Keep a copy of your data in another team's or company's system up to date

Send another system only the changed records, know what it has really stored, and repair differences, although you cannot change its code or open its database.

## In short

**Usual way:** In our judgement, most teams start with a complete export on a schedule, and then add a job that sends records changed since the last run. We found no survey. Large platforms document the same combination of one full run, then changes, and a new full run when the position is lost. You need the saved state for each record on this page when single records are refused, or when nobody can say which records the other side has.

**Simpler option:** Send a complete file or list every night, with a run id and the number of records. The receiver checks the number, replaces its copy in one step, and refuses a run that is empty or much smaller than the last one. This also repairs deletes and earlier mistakes. When it becomes too slow, add a scheduled job for changed records, and keep the complete run as a regular repair.

**Too much when:** All records fit into one file or a few requests. Send everything on a schedule. The other side can ask your API when it needs a record, or read a list of changes with a cursor.

**Traps:**
- **A record counts as synchronised only if the receiver said that it stored this version.** checkpointing by confirmed version. The import fails after a 202 answer, and the record is never sent again.
- **An older state never replaces a newer one, also during a full resend.** A slow resend writes yesterday's price over today's.
- **Sending a record again changes nothing.** upsert. A lost answer creates the same customer twice.
- **A deleted record disappears from the copy and does not return.** The row is gone before the job runs, and the partner keeps selling the product.

**Try first:** Answer 202, then let the import of one record fail. Expect: The record stays unconfirmed and visible, and is sent again after the repair.

**Sources:**
- Google Calendar API, Synchronize resources efficiently: "This should trigger a full wipe of the client’s store and a new full sync." https://developers.google.com/calendar/api/guides/sync
- Public Health England, a government health agency that received test results from laboratories, 2020: An automated process loaded files with positive results into central systems. Some files were too large, and 15,841 cases from about a week were missing in the daily figures and reached contact tracing late. The first repair was to split large files. https://www.gov.uk/government/news/phe-statement-on-delayed-reporting-of-covid-19-cases
- woocommerce/google-listings-and-ads: The hash covers the final message and its destination, so a product is not skipped after a change of account or mapping. https://github.com/woocommerce/google-listings-and-ads/blob/838a1e9b33d5/src/Product/BatchProductHelper.php#L751-L758
- dhis2/dhis2-core: The saved time is taken near the start of the run. The code has a branch for failed pages, but a failed page is only skipped, so the time is saved anyway. Do not copy this part. https://github.com/dhis2/dhis2-core/blob/45c824f16bef/dhis-2/dhis-services/dhis-service-dxf2/src/main/java/org/hisp/dhis/dxf2/sync/DataValueSynchronization.java#L114-L123
- Automattic/jetpack: The waiting list has a limit. A dropped change is reported as data loss, not hidden. https://github.com/Automattic/jetpack/blob/4ff91f8aff9d/projects/packages/sync/src/class-listener.php#L359-L368

## Fits when
- A partner or another team keeps its own copy of your records, such as products or orders.
- Sending everything each time is too slow, too expensive or over the partner's limits.

## Too much when
- All records fit into one file or a few requests. Send everything on a schedule.
- The other side can ask your API when it needs a record, or read a list of changes with a cursor.
- Both sides belong to one team and can share a database or a message broker.

## Simpler option
Send a complete file or list every night, with a run id and the number of records. The receiver checks the number, replaces its copy in one step, and refuses a run that is empty or much smaller than the last one. This also repairs deletes and earlier mistakes. When it becomes too slow, add a scheduled job for changed records, and keep the complete run as a regular repair.

## What most teams do
In our judgement, most teams start with a complete export on a schedule, and then add a job that sends records changed since the last run. We found no survey. Large platforms document the same combination of one full run, then changes, and a new full run when the position is lost. You need the saved state for each record on this page when single records are refused, or when nobody can say which records the other side has.

**The examples below:** DHIS2 follows the usual way for simple data values, with one time of the last success. Google for WooCommerce is an ordinary shop plugin with state for each product. Jetpack is special because of its size and because one company writes both sides.
- Google Calendar API, Synchronize resources efficiently (official docs): "This should trigger a full wipe of the client’s store and a new full sync." The documented way is a full sync, then changes only, and a full sync again when the saved position is no longer valid. Here the owner of the copy asks for changes. https://developers.google.com/calendar/api/guides/sync
- Microsoft Graph, delta query overview (official docs): "Your application must be prepared for replays, which occur when the same change appears in subsequent responses." Repeated changes are normal in this kind of synchronisation, and the receiver must handle them. https://learn.microsoft.com/en-us/graph/delta-query-overview

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Public Health England, a government health agency that received test results from laboratories, 2020:** An automated process loaded files with positive results into central systems. Some files were too large, and 15,841 cases from about a week were missing in the daily figures and reached contact tracing late. The first repair was to split large files. "some files containing positive test results exceeded the maximum file size" **For you:** Send the number of records with each file, compare it with the number stored, and alert before a file reaches the limit. https://www.gov.uk/government/news/phe-statement-on-delayed-reporting-of-covid-19-cases
- **Heroku, whose product Heroku Connect copies data between Salesforce and PostgreSQL, 2024:** The product reads changes in time windows. Changes from long transactions became visible after their window had passed and were missed. It reads each window a second time later. These second reads first had no limit and used many database connections, so they were limited. "the polling window could have already moved on to capture the next set of changes" **For you:** If you select changes by time, read each period again later, and limit the speed of this repair work. The author sells something here: Heroku Connect, the product described https://heroku.com/blog/optimizing-data-reliability-heroku-connect-drift-detection

Not found: A report by a small product company about pushing its own data to a partner, a team that went back from changes to complete exports, and numbers on differences found by comparison. Most search results were guides by sellers of integration tools.

## Patterns in it
- [Checkpointing](patterns/checkpointing.md): Remembers, for each record, the last version that the receiver confirmed as stored.
- [Upsert](patterns/upsert.md): The receiver writes by your permanent id, so a repeat does not make a second record.
- [Optimistic Concurrency Control](patterns/optimistic-concurrency-control.md): The receiver refuses a version lower than the one it has.
- [Soft Delete](patterns/soft-delete.md): Keeps the id and version of a deleted record until the delete is confirmed.
- [Retry](patterns/retry.md): Repeats temporary failures with growing delays and respects Retry-After.
- [Reconciliation](patterns/reconciliation.md): Finds differences by comparison, or repairs them by a regular full resend.
- [Data Contract](patterns/data-contract.md): Writes down fields, empty and missing values, versions, deletes, limits and confirmations.
- [Expand-Contract Migration](patterns/expand-contract-migration.md): Orders a format change so that old and new releases work together.
- [Dead Letter Queue](patterns/dead-letter-queue.md) (optional): Sets aside records that are always refused. Needed when a bad record can block others.
- [Outbox Pattern](patterns/outbox.md) (optional): Saves each change as a message. Needed when the receiver must see every step, not only the latest state.

## Related pages
- [Delete everything about a user or customer, in every store, and be able to show it](delete-a-users-data-completely.md)
- [Keep a search index in step with the database without losing or reversing changes](keep-search-in-sync-with-the-database.md)
- [Keep an application usable without a connection and send the changes later](work-offline-and-sync-later.md)
- [Choose how application data reaches a warehouse for reports](move-app-data-to-a-warehouse.md)

## How it fits together
Our summary, not evidence.
1. Agree on permanent id, version, meaning of a confirmation, limits, and who repairs differences. Send only needed fields, above all with personal data. Block sending from test systems and restored copies.
2. Raise a record's version in the same transaction as each change, also when a child row changes. A clock time is not a safe version if two servers write.
3. Keep a send table with record id, receiver, confirmed version, last error and next attempt. A record waits when its version is higher than the confirmed one.
4. If you use one "changed since" time instead, save the start of the run, not its end, and only after all pages succeeded. Read some extra minutes again, because a slow transaction can commit a row with an older time.
5. Make repeats harmless before you turn on retries. The receiver writes by id, refuses a lower version and lets an equal one replace the record. If it cannot compare versions, allow one open request per record, and after a timeout send the current state once more later, because the old request can arrive late.
6. Build messages from the current rows. If confirmed records leave the list, read the first page again or continue after the last id. Going to page two skips records.
7. Close a batch at the limit in bytes or records. If it is refused as too large, halve it. Set aside a single record that is too large. Agree on compression and whether the limit counts before or after unpacking. The receiver must limit the unpacked size.
8. Read the result of each record. An answer such as 200 or 202 may prove only that the message arrived. Confirm a record only when the answer says that this version is stored. If the import runs later, ask for its result.
9. Save the version that you sent as confirmed, not the current one. An edit made during the request then stays waiting.
10. Send a delete as id, higher version and marker. Count "does not exist" as success. A record that this receiver may no longer see is also a delete. The receiver keeps the marker for longer than an old message can arrive. Ask for separate proof if the law requires erasure.
11. Compare counts and checksums for ranges of ids, and divide a range that differs. Use the same fields, filters, text encoding and rounding on both sides, and leave out waiting records.
12. If you cannot read the other side, ask for a daily file of ids and versions. Without one, let the partner confirm a known test record, and plan regular full resends.
13. Do a full resend (reset the confirmed versions) at the start, after a mapping change or lost messages, after a restore, and before the receiver's expiry date. Use the same version rules, a lower speed than live changes, and a saved position.
14. A full resend does not remove extra records. Mark its start and end with a run id. Only after an end message with the right count may the receiver delete older records that the run did not contain.
15. If you restored your own database, your versions went back and new changes are refused. Agree on a generation number that is compared first, and raise it.
16. Change the format in steps. The receiver first accepts the old and the new form, then the sender changes, then the old form ends. Put a format version in each message, and test both sides with the same saved examples.
17. Alert on the oldest waiting record, refused records, a missing run, an unusual day with nothing to send, and an old comparison. Show the reason for a refusal, and try again after the record or mapping changed.

## What must stay true
- **A record counts as synchronised only if the receiver said that it stored this version.** checkpointing by confirmed version. The import fails after a 202 answer, and the record is never sent again.
- **An older state never replaces a newer one, also during a full resend.** A slow resend writes yesterday's price over today's.
- **Sending a record again changes nothing.** upsert. A lost answer creates the same customer twice.
- **A deleted record disappears from the copy and does not return.** The row is gone before the job runs, and the partner keeps selling the product.
- **One bad record does not stop the others.** dead-letter-queue or another place for refused records. The same page fails in every run.
- **A difference is found or repaired within a known time.** reconciliation. A lost change stays wrong until somebody edits that record again.

## Tests worth having
- **Accepted but not stored:** Answer 202, then let the import of one record fail. Expect: The record stays unconfirmed and visible, and is sent again after the repair.
- **Lost answer:** Cut the connection after the receiver stored a batch. Expect: The batch is sent again, and the copy has each record once.
- **Edit during the request:** Change a record before its confirmation arrives. Expect: The new version goes out in the next run.
- **Late old message:** Deliver an old update after a newer one and after a delete. Expect: The newer state stays.
- **Bad records first:** Put more than one page of refused records and one oversized record at the front. Expect: Healthy records still arrive, and the bad ones are listed.
- **Interrupted full resend:** Stop it halfway, edit and delete records, then continue. Also start one from an empty source. Expect: The copy matches the source. An empty or incomplete run deletes nothing.
- **Silent difference:** Change and remove records directly in a test copy of the receiver. Expect: The comparison or the next full resend repairs both within the promised time.
- **Different releases:** Run old and new senders against new and old receivers. Expect: Known fields arrive, and an unknown field does not empty others.

## woocommerce/google-listings-and-ads
WooCommerce plugin in PHP that copies a shop's products to Google Merchant Center, a system of another company. License: GPL-3.0.

**Limits of this example:** It compares a hash of the outgoing message, not a version. We found no use of the optional version number in Google's API.

**Code and documents:**
- The hash covers the final message and its destination, so a product is not skipped after a change of account or mapping. https://github.com/woocommerce/google-listings-and-ads/blob/838a1e9b33d5/src/Product/BatchProductHelper.php#L751-L758
- Unchanged products are sent again after 25 days by default, before Google drops them. https://github.com/woocommerce/google-listings-and-ads/blob/838a1e9b33d5/src/Product/ProductRepository.php#L391-L399

**What the authors wrote** (the part after the quote is our reading):
- 2026-11-06 (pull request, merged): "The hash changed on every run" The message contained the current time for some sales, so these products were never skipped. https://github.com/woocommerce/google-listings-and-ads/pull/4023
- 2026-11-13 (pull request, merged): "products would never be resubmitted before they expire on Google" A skipped product now updates only its status, not the last sent time. https://github.com/woocommerce/google-listings-and-ads/pull/4074

## dhis2/dhis2-core
Health information system in Java. An installation can push its data to another DHIS2 server on a schedule. License: BSD-3-Clause.

**Limits of this example:** Both sides run the same product. Simple data values use one "last success" time. It moves even when a page failed, so the changes on that page are not sent again unless they change again. Other records have their own time, but records that keep failing can keep others waiting. We found no comparison of both sides in the files we read.

**Code and documents:**
- The saved time is taken near the start of the run. The code has a branch for failed pages, but a failed page is only skipped, so the time is saved anyway. Do not copy this part. https://github.com/dhis2/dhis2-core/blob/45c824f16bef/dhis-2/dhis-services/dhis-service-dxf2/src/main/java/org/hisp/dhis/dxf2/sync/DataValueSynchronization.java#L114-L123
- The sender waits for the import report and takes the stored records from it, not from the HTTP status. https://github.com/dhis2/dhis2-core/blob/45c824f16bef/dhis-2/dhis-web-api/src/main/java/org/hisp/dhis/webapi/controller/tracker/sync/BaseDataSynchronizationWithPaging.java#L418-L445

**What the authors wrote** (the part after the quote is our reading):
- 2018-05-30 (pull request, merged): "Every TEI now holds an information about when it was last synced" A TEI is a tracked person or thing. Progress is now saved for each record. The text gives no reason. https://github.com/dhis2/dhis2-core/pull/1986
- 2026-07-14 (pull request, merged): "Make the asynchronous sync request synchronous so the response is processed after the job completes" The sender now waits for the import result. The change also treats "already deleted" as success and lets one bad record fail alone. It was merged for version 2.42 and later brought to the main branch. https://github.com/dhis2/dhis2-core/pull/24249

## Automattic/jetpack
WordPress plugin suite in PHP. Its sync package keeps a copy of each site's data on WordPress.com. Site owners update the plugin at different times. License: GPL-2.0-or-later.

**Limits of this example:** One company writes both sides, but the full receiver is not public, so we could read only the sender. It relies on an ordered queue, not on record versions. If sending stops while many changes wait, new changes are dropped. This is more than most teams need.

**Code and documents:**
- The waiting list has a limit. A dropped change is reported as data loss, not hidden. https://github.com/Automattic/jetpack/blob/4ff91f8aff9d/projects/packages/sync/src/class-listener.php#L359-L368
- Differences are found by dividing id ranges and repaired by a full sync. The same text warns that a new field can arrive without being stored, because each side has its own list. https://github.com/Automattic/jetpack/blob/4ff91f8aff9d/projects/packages/sync/AGENTS.md#L123-L167

**What the authors wrote** (the part after the quote is our reading):
- 2021-10-13 (pull request, merged): "this difference in the field data leads to a mismatch in the checksums" Both sides stored text in different encodings, so equal records looked different. https://github.com/Automattic/jetpack/pull/21350
- 2026-09-02 (pull request, merged): "Any drift between the two makes the affected table permanently fail its checksum audit" The two teams compared different columns. A test now fails when one side changes its list. https://github.com/Automattic/jetpack/pull/51786

## Lessons
- Save progress for each record, and take it from the import result (DHIS2). With one time for everything, one bad record repeats all others.
- Compare the final message to skip unchanged records, and keep the current time out of it (Google for WooCommerce).
- Ask how long the receiver keeps an unchanged record (Google for WooCommerce).
- If a waiting list has a limit, record that changes were lost (Jetpack). Then start a full resend.
- A comparison is a shared format too. Different columns or text encoding give false differences (Jetpack).
- See keep-search-in-sync-with-the-database if you control both sides, send-webhooks-reliably for customers' servers, and change-a-public-api-without-breaking-clients for ending an old format.

## What this does not show
No example uses a version check by the receiver. The send table, the generation number, the removal of extra records after a full run, the daily file of ids, the alerts, the steps of a format change and the failure tests are our own advice. We read the code and did not run it, and found no measured results.

Links checked on 2026-12-24. No person has reviewed this page yet.

Online: https://glak.dev/architectures/keep-a-copy-in-another-system-up-to-date/
