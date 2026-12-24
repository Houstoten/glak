# Delete everything about a user or customer, in every store, and be able to show it

Accept one deletion request, hide the user or customer at once, and remove their data from every database, index, cache, file store and outside service, so that a crash cannot leave a part behind and a record shows what was removed and when.

## In short

**Usual way:** An ordinary team usually deletes the account and its rows in the main database with a job or cascading foreign keys, and clears outside services with a written checklist. That is our judgement; we found no survey. In the European Union the answer to the person is normally due within one month, so a slow but complete process is acceptable. You need saved progress for each store when data lives in several stores or the checklist has already missed one.

**Simpler option:** Keep everything about the user in one database with foreign keys that delete child rows. In one transaction, delete the user and insert a row with the user's id, the date and who asked. Remove files with a scheduled job that looks for files without an owner and skips new ones, because an upload may still be running. In the European Union you must answer such a request within one month, so the job needs a date by which it is finished and someone who looks when it is not.

**Too much when:** All the data is in one database, foreign keys cover every table, and the largest account can be deleted in one short transaction. You only hide or archive an account and nobody has asked for the data to be removed.

**Traps:**
- **An accepted request is never lost.** outbox. The worker is stopped by a deploy, and the account stays half deleted while the user believes it is gone.
- **From the moment of the request, the account is hidden and accepts no new data.** Friends still see the profile for hours, and new messages are saved after their table was already cleaned.
- **An interrupted deletion continues and finally finishes, even for the largest customer.** checkpointing. One huge delete runs out of time on every attempt, and the biggest customers are never deleted.
- **Running a step twice changes nothing more and does not fail.** The second run stops with "not found" at the first store, and the later stores keep the user's data.

**Try first:** Kill the worker after two of five stores are done, then restart it. Expect: The other three stores are cleaned without a new request.

**Sources:**
- European Data Protection Board, guide for small businesses: "When data subjects exercise one of their rights, the controller must respond within one month." https://www.edpb.europa.eu/sme-data-protection-guide/respect-individuals-rights_en
- Brandur Leach, a developer who worked at Heroku and Stripe, 2022: His employers marked rows as deleted and kept them. Foreign keys no longer protected the data, and the real deletion later needed one query over 30 tables that can break when a table is added. A former colleague later told him that Stripe did restore customers in rare cases. https://brandur.org/soft-deletion
- mastodon/mastodon: The deletion request and the mark on the account are saved in one transaction. Open streaming connections are then closed. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/models/account.rb#L324-L333
- PostHog/posthog: Large deletes repeat "delete the next rows" without a limit on attempts. Two errors that a retry cannot fix stop the workflow at once. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/temporal/delete_teams/workflows.py#L42-L51
- getsentry/sentry: Asking again for the same object updates the existing request instead of adding a second one. https://github.com/getsentry/sentry/blob/a1e2e0476be4/src/sentry/deletions/models/scheduleddeletion.py#L76-L85

## Fits when
- Users or customers can ask for deletion, by law, by contract or through a button in the product.
- Their data is in more than one place, such as a main database, a search index, an analytics store and file storage.
- A deletion can take minutes or hours, so a deploy or a crash during it is likely.

## Too much when
- All the data is in one database, foreign keys cover every table, and the largest account can be deleted in one short transaction.
- You only hide or archive an account and nobody has asked for the data to be removed.

## Simpler option
Keep everything about the user in one database with foreign keys that delete child rows. In one transaction, delete the user and insert a row with the user's id, the date and who asked. Remove files with a scheduled job that looks for files without an owner and skips new ones, because an upload may still be running. In the European Union you must answer such a request within one month, so the job needs a date by which it is finished and someone who looks when it is not.

## What most teams do
An ordinary team usually deletes the account and its rows in the main database with a job or cascading foreign keys, and clears outside services with a written checklist. That is our judgement; we found no survey. In the European Union the answer to the person is normally due within one month, so a slow but complete process is acceptable. You need saved progress for each store when data lives in several stores or the checklist has already missed one.

**The examples below:** No example is as small as an ordinary application. Mastodon is closest, with one main database and files. PostHog and Sentry are special because they keep very large event stores beside it.
- European Data Protection Board, guide for small businesses (guide): "When data subjects exercise one of their rights, the controller must respond within one month." This gives the normal legal time limit in the European Union. It is a rule and does not show how teams build the deletion. https://www.edpb.europa.eu/sme-data-protection-guide/respect-individuals-rights_en
- Django documentation, on_delete (official docs): "Cascade deletes. Django emulates the behavior of the SQL constraint ON DELETE CASCADE and also deletes the object containing the ForeignKey." Deleting related rows together with the parent is a standard option of a common framework. https://docs.djangoproject.com/en/5.2/ref/models/fields/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Brandur Leach, a developer who worked at Heroku and Stripe, 2022:** His employers marked rows as deleted and kept them. Foreign keys no longer protected the data, and the real deletion later needed one query over 30 tables that can break when a table is added. A former colleague later told him that Stripe did restore customers in rare cases. "never once, in ten plus years, did anyone at any of these places ever actually use soft deletion to undelete something" **For you:** Marking a row as deleted is only a short first step. Set a date for the real deletion. If you need old rows for support, he suggests one separate table for deleted records that is easy to empty. https://brandur.org/soft-deletion
- **Atlassian, the large company behind Jira and Confluence, 2022:** A script should have removed one old app, but it received the ids of whole customer sites. It deleted 883 sites of 775 customers in 23 minutes. Restoring them took up to 14 days for some customers. "There was no warning signal to confirm the type of deletion (site or app) being requested." **For you:** The opposite mistake also happens: deleting too much. Let the deletion code check what kind of thing an id names, start with a few customers, and keep a short time in which the deletion can be undone. https://www.atlassian.com/blog/how-we-build/post-incident-review-april-2022-outage
- **Facebook, a very large social network, 2020:** Developers must write next to each data type what happens to it when its owner is deleted. New types without this cannot store data. The system hides the data at once, deletes in the background and keeps a log for a limited time to undo mistakes. "Without a framework like DELF, well-meaning developers make mistakes." **For you:** You do not need the framework, but copy the rule. An automatic check can fail when a new table with user data has no entry in the deletion list. https://engineering.fb.com/2020/08/12/security/delf/

Not found: No first-hand report was found from a small company that deletes data in outside services as well. Twitter's article on the subject could not be opened.

## Patterns in it
- [Soft Delete](patterns/soft-delete.md) (optional): Marks the account as deleted at once, so it cannot sign in, be shown or receive new data while the real deletion runs. It is only the first step. Needed when the person may change their mind, or when the deletion takes long. Tell them the final date.
- [Outbox Pattern](patterns/outbox.md): Saves the deletion request in the same transaction as the mark. Workers start from this saved row, not from a message that can be lost.
- [Checkpointing](patterns/checkpointing.md): Records progress for each store and deletes in small batches, so a restart continues instead of starting again or stopping for good.
- [Idempotent Operations](patterns/idempotent-operations.md): Allows one open request per account, and makes "already gone" count as success when a step runs twice.
- [Retry](patterns/retry.md): Repeats a failed step with a delay, and reports it to a person when it keeps failing.
- [Reconciliation](patterns/reconciliation.md): Counts what is left in each store after the deletion, and keeps the request open until the count is zero or a person accepts the rest.
- [Audit Log](patterns/audit-log.md): Keeps who asked, when, and the result for each store, without the deleted personal data.
- [Cache Invalidation](patterns/cache-invalidation.md) (optional): Removes cached copies of the user's data and of the counters it changed.
- [Durable Execution](patterns/durable-execution.md) (optional): Runs the steps as one saved workflow that continues after a crash. It can replace your own progress table.
- [Orphan Cleanup](patterns/orphan-cleanup.md) (optional): Finds rows and files whose owner no longer exists, for example those left by an older version of the deletion code.
- [Dead Letter Queue](patterns/dead-letter-queue.md) (optional): Holds steps that failed too many times, so that a person can see and restart them.
- [Priority Queue](patterns/priority-queue.md): The Mastodon example sends delete messages to followers and relays through the normal queue and to all other servers through a low-priority queue.

## Related pages
- [Keep a copy of your data in another team's or company's system up to date](keep-a-copy-in-another-system-up-to-date.md)
- [Keep an application usable without a connection and send the changes later](work-offline-and-sync-later.md)
- [Keep a search index in step with the database without losing or reversing changes](keep-search-in-sync-with-the-database.md)
- [Know when an item that passes through several services is finished](know-when-an-item-is-finished-across-services.md)

## How it fits together
Our summary, not evidence.
1. Keep one list in the code of every store and table that holds data about a person or customer. For each entry, say whether it is deleted, expires by itself, or is kept, and why.
2. Check who is asking. In one transaction, mark the account as deleted and insert one deletion request. A unique key on the account allows only one open request, and a second call returns the first one. If you want to send a final message, save the address in the request and remove it after sending.
3. End sessions, revoke keys and stop new writes for the account. Also refuse late writes, such as events still waiting in a queue.
4. If you offer a waiting period, set the start date in the request. When the date comes, lock the account row, stop if the account was restored, and otherwise mark the request as started in the same transaction. A restore uses the same lock and is refused after the start. Without this, a restore can arrive between the check and the first delete.
5. Create one step for each store. Delete in small batches and save the progress after each batch. Let the code check what kind of thing an id names, such as one user or a whole organisation, and refuse a list that is larger than expected. Start with a few, and keep a short time in which the deletion can be undone.
6. Before you delete a row that is the only pointer to other data, such as a file key or the id of an outside resource, delete that data or save the pointer in the request.
7. Clear caches and search entries, and ask outside services to delete their copy. Save their answer.
8. Delete the account row last, or keep an empty row if the name must not be used again.
9. Count what is left in each store. If a count fails or runs out of time, record "unknown", not zero.
10. Mark the request complete only when every store is done, and only then tell the customer. List anything kept, with the reason and its end date.
11. Keep the ids of deleted accounts for as long as backups exist, and delete those accounts again after a restore. This step is our advice; the examples below do not show it.

## What must stay true
- **An accepted request is never lost.** outbox. The worker is stopped by a deploy, and the account stays half deleted while the user believes it is gone.
- **From the moment of the request, the account is hidden and accepts no new data.** Friends still see the profile for hours, and new messages are saved after their table was already cleaned.
- **An interrupted deletion continues and finally finishes, even for the largest customer.** checkpointing. One huge delete runs out of time on every attempt, and the biggest customers are never deleted.
- **Running a step twice changes nothing more and does not fail.** The second run stops with "not found" at the first store, and the later stores keep the user's data.
- **A short outage of one store does not end the deletion there.** retry. The profile is gone, but the user's old posts still appear in search.
- **A request is complete only after every store was checked.** reconciliation. The customer gets the message "all your data is deleted", and later finds it in an export.
- **You can say later what was deleted, when, and at whose request.** A former customer asks for proof, and support can only say that the account cannot be found.

## Tests worth having
- **Crash in the middle:** Kill the worker after two of five stores are done, then restart it. Expect: The other three stores are cleaned without a new request.
- **Two requests at once:** Send the deletion request twice in parallel. Expect: One request exists, and both callers see the same one.
- **Restored account:** Request deletion, restore the account during the waiting period, then let an old delayed job run. Expect: The job reads the account again and deletes nothing.
- **One store is down:** Make the search index unavailable during the deletion. Expect: The request stays open and names the search index. It finishes after the index returns.
- **Late event:** Put an event for the account in the queue before the request, and let it arrive after the deletion. Expect: The event is refused, or the next check finds and removes it.
- **Forgotten table:** Add a table with a user id and do not add it to the list of stores. Expect: An automatic test fails and names the table.
- **Largest account:** Delete a copy of your largest account, with realistic data. Expect: Every batch stays short, and other users see no slowdown.

## mastodon/mastodon
Open-source social network server, written in Ruby on Rails. Servers run by different people exchange posts. License: AGPL-3.0.

**Limits of this example:** The linked code does not count what is left afterwards. The request row is removed at the end, and there is no result for each store. By default an account row with the username and the deletion date stays. Reported posts and their media are kept while a report is open. Other servers are asked to delete their copy, but this code does not learn whether they did. If the first job is lost, the saved request is picked up after 30 days by an administrator job, which disables the user record instead of deleting it.

**Code and documents:**
- The deletion request and the mark on the account are saved in one transaction. Open streaming connections are then closed. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/models/account.rb#L324-L333
- The job has a lock, reads the account again and stops if it is active. An account that is already gone counts as done. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/workers/account_deletion_worker.rb#L6-L17
- The list of things to remove, in order. The account row comes last and is kept if the username is reserved. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/services/delete_account_service.rb#L149-L166
- For each batch of the user's favourites, the counters, the cache and, if it is enabled, the search index are updated before the rows are deleted. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/services/delete_account_service.rb#L200-L208
- Delete messages to other servers are queued in bulk. Servers of followers and relays use the normal queue, and all others a low-priority queue. https://github.com/mastodon/mastodon/blob/aa681189f3ef/app/services/delete_account_service.rb#L280-L288

**What the authors wrote** (the part after the quote is our reading):
- 2022-11-09 (pull request, merged): "account deletions, especially local ones, are very expensive and will fill up sidekiq's really quickly" Requests that became due were all started once a day. The change starts a few every two minutes, and only when the queue is nearly empty. https://github.com/mastodon/mastodon/pull/20222
- 2023-07-04 (pull request, merged): "Fix an edge case where an account can get wrongfully deleted" A delayed job could delete an account that a moderator had restored. The fix reads the account's state again when the job starts. https://github.com/mastodon/mastodon/pull/25711
- 2026-08-26 (pull request, merged): "It is also a minor privacy concern, as servers who would otherwise not know about an account would learn about its (previous) existence without a good reason." Telling every known server about a deletion also tells servers that never had the data. With a certain setting, the message now goes only to servers that probably know the account. https://github.com/mastodon/mastodon/pull/40283
- 2026-09-21 (pull request, merged): "a proper fix would be to add the missing foreign keys" Link rows stayed behind after the posts were deleted. In our view, a hand-written list misses such rows, and a foreign key would have caught them. https://github.com/mastodon/mastodon/pull/40624
- 2026-09-22 (pull request, merged): "we still need something clean up statuses already left behind" Reported posts were kept without a deletion mark, so the later cleanup never found them. The fix helps only future deletions; the issue about posts already left behind (40618) was still open when we checked. https://github.com/mastodon/mastodon/pull/40650

## PostHog/posthog
Open-source product analytics platform. It keeps application data in PostgreSQL and events in ClickHouse, a column store. License: MIT, except for the ee directory.

**Limits of this example:** The email that says the project "and all its data" is deleted is sent after the ClickHouse deletion is queued, not after it has run. The step that queues it runs after the PostgreSQL rows are gone and is tried at most five times. The ClickHouse job counts leftover rows but marks requests as verified whatever the count says, even when it could not count. Deletion of session recordings is best effort; if it cannot be queued, they stay until they expire.

**Code and documents:**
- Large deletes repeat "delete the next rows" without a limit on attempts. Two errors that a retry cannot fix stop the workflow at once. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/temporal/delete_teams/workflows.py#L42-L51
- One saved request for each team asks for the ClickHouse deletion. Repeating the step adds no second request. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/temporal/delete_teams/activities.py#L174-L190
- The request survives the deletion of the team. It stores who asked, when, and a verification date. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/models/async_deletion/async_deletion.py#L20-L33
- One list names the ClickHouse tables that a deletion must reach. A document explains each entry, exception and known gap. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/models/deletion_targets.py#L1-L14
- Leftover rows and failed counts are logged as errors, but the requests still get a verification date. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/dags/deletes.py#L1290-L1313

**What the authors wrote** (the part after the quote is our reading):
- 2026-06-10 (pull request, merged): "is silently lost when its worker dies (OOM, deploy, broker redelivery)" One long background task left large customers half deleted. The change adds a saved workflow with a separate, repeatable step for each part. It was first released behind a switch that was off. https://github.com/PostHog/posthog/pull/62708
- 2026-07-24 (pull request, merged): "while the duckgres warehouse survived fully alive" Deleting the organization removed the only pointer to a separate data warehouse, which kept receiving data. The warehouse is now shut down first, and the rest waits for that. https://github.com/PostHog/posthog/pull/73514
- 2026-08-28 (pull request, merged): "So a mutation that ran and matched nothing still ends with those rows recorded as erased in Postgres." A "verified" date existed, but nothing had been checked. The change added a count of leftover rows. https://github.com/PostHog/posthog/pull/90689
- 2026-09-16 (pull request, merged): "a deleted team's embedded documents stayed until the TTL dropped their weekly part" A newer feature had copied text into another table that the deletion did not know about. We read this as the reason to keep one list of all stores. https://github.com/PostHog/posthog/pull/101775
- 2026-09-23 (pull request, merged): "A run can now mark requests verified without proving the rows are gone" The count had to read the whole table and could not finish, so making it a condition blocked every request. The authors went back to a report and say they would block again once the count is affordable. https://github.com/PostHog/posthog/pull/105317

## getsentry/sentry
Error tracking and performance monitoring platform, written mostly in Python and TypeScript. License: FSL-1.1-Apache-2.0.

**Limits of this example:** The scheduled row is deleted when the main deletion ends, so it does not show that the work was completed. A separate table records the wish to delete an organization, and its own comment says that it does not account for failed deletions. Error events are deleted by separate tasks, which can still be running or can fail after the main deletion has ended. An operator can also switch those tasks off for a project; they then log a warning and stop.

**Code and documents:**
- Asking again for the same object updates the existing request instead of adding a second one. https://github.com/getsentry/sentry/blob/a1e2e0476be4/src/sentry/deletions/models/scheduleddeletion.py#L76-L85
- A request that is still in progress six hours after its planned time is released, so the next run starts it again. https://github.com/getsentry/sentry/blob/a1e2e0476be4/src/sentry/deletions/tasks/scheduled.py#L94-L102
- The task checks that the deletion is still wanted, removes one part, and queues itself again. The request row goes only when nothing more is left for this task. https://github.com/getsentry/sentry/blob/a1e2e0476be4/src/sentry/deletions/tasks/scheduled.py#L232-L255
- The event store is used to find what to delete in the node store, so its own rows are removed afterwards. https://github.com/getsentry/sentry/blob/a1e2e0476be4/src/sentry/deletions/tasks/nodestore.py#L153-L173
- A record of the request stays after the organization is gone. The comment states what it does not prove. https://github.com/getsentry/sentry/blob/a1e2e0476be4/src/sentry/models/deletedorganization.py#L8-L19

**What the authors wrote** (the part after the quote is our reading):
- 2021-09-07 (pull request, merged): "This will allow us to retry organization deletions that fail in the future, and eventually delete everything." Some organizations were stuck in "pending deletion" in production. The authors wanted a saved request that can be tried again. https://github.com/getsentry/sentry/pull/28428
- 2021-10-20 (pull request, merged): "Firing this signal when the delete is not going to proceed has led to organizations not being un-deleteable" Other code reacted to the deletion before it was certain, and deleted a restored organization again. The check now comes first. https://github.com/getsentry/sentry/pull/29443
- 2023-10-09 (pull request, merged): "thus leave behind an orphaned `File`" A fast bulk delete skipped the code that also removes the file. Fast paths need their own step for files. https://github.com/getsentry/sentry/pull/57777
- 2025-08-01 (commit): "the groups can be deleted by the time we're ready to delete the events" A later step needed a value from a row that an earlier step had removed. The value is now passed along with the task. https://github.com/getsentry/sentry/commit/c5fbddb1b924
- 2026-10-30 (pull request, merged): "Groups ended up deleted in Postgres while Snuba kept returning their events." One short failure ended the chain of event deletions for good, without a report. The fix, opened by the project's bot account, lets the retry rule work again. https://github.com/getsentry/sentry/pull/129327

## Lessons
- Save the request together with the mark on the account (Mastodon). PostHog lost deletions when they existed only as a running background task.
- Keep one list of every place that stores personal data. All three projects had to fix deletions that left something behind.
- Delete what a row points to before the row itself (PostHog's data warehouse, Sentry's event data).
- Read the state again just before deleting. Mastodon and Sentry both had restored accounts or organizations that were deleted anyway.
- A "verified" date proves only what was checked. PostHog's check became too expensive to wait for, so plan early how you will count what is left in a large store.
- None of the three examples has one record that shows completion for every store. If you must prove a deletion, you need to build that part.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/delete-a-users-data-completely/
