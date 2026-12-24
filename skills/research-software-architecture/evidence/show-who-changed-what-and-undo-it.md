# Show who changed what, and undo it

Keep a history of changes that customers, support staff and auditors can read, and let a user take back a change without destroying what others did later.

## In short

**Usual way:** Our judgement is that ordinary teams use a library or a small table that is filled when a record is saved through the framework, and show it to staff first. Django's own admin pages keep such a list by default. A general undo button is less common, and people usually enter the old value again. We found no survey that measures this. The sign that you need more is an auditor or large customer who asks for proof, or bulk updates that do not appear in the history.

**Simpler option:** Add one history table and write to it in the same transaction as the change. Each row has the record's type and id, the action, the changed fields with old and new values, the actor, the time, and a request id. Many frameworks have a well-known library for this, and it is the usual start. Offer no undo button at first. People can read the old value and enter it again. This stops being enough when users undo often, when a change touches many records, or when an auditor asks for proof that staff cannot alter the history.

**Too much when:** Nobody would read the history. "Created by", "updated by" and two time columns answer most questions. Only one kind of mistake matters, such as deleting. A trash folder with a time limit is simpler. See the soft-delete pattern.

**Traps:**
- **A saved change has an entry, and an entry belongs to a saved change.** Without unit-of-work, a crash after the change leaves a hole in the history. An entry written too early reports a change that was rolled back.
- **Every entry names a person, a job or a system, and says which.** Without a rule for actors in audit-log, changes by background jobs are missing or appear to have no author.
- **An undo never removes a later change without telling the user.** Without optimistic-concurrency-control, taking back Monday's price also removes Tuesday's correct tax rate.
- **The history shows nobody more than they may see in the record itself.** Without rbac on every way to read it, a hidden comment or old address is found through the history or a report tool.

**Try first:** Make a change and force an error before the commit. Expect: Neither the change nor an entry exists.

**Sources:**
- Django documentation, the admin site: "The LogEntry class tracks additions, changes, and deletions of objects done through the admin interface." https://docs.djangoproject.com/en/6.0/ref/contrib/admin/
- Trusted Health, a job platform for nurses, with a Rails application, 2026: Their history was written by Rails model hooks and missed bulk updates, migrations and raw SQL. They moved it to database triggers that also store the user and request. After more than a year it tracks 94 tables and holds roughly 30 million changes. Disk space, not speed, became the thing to watch. https://www.trustedhealth.com/technology/irontrail
- netbox-community/netbox: The hook runs after each save. It stops when no request is known. https://github.com/netbox-community/netbox/blob/e5ccb4c98b3c/netbox/core/signals.py#L107-L120
- PostHog/posthog: The other choice and its reason. A problem with the history must not make the user's request fail. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/models/activity_logging/activity_log.py#L977-L1005
- discourse/discourse: Permission is checked for the old version and for the post. Then the old text is taken from the stored change. https://github.com/discourse/discourse/blob/6693a3b5545d/app/controllers/posts_controller.rb#L629-L651

## Fits when
- Several people edit the same records, and they ask who changed a value and when.
- A customer contract or an auditor asks for proof of changes to settings, rights or prices.
- Users make mistakes that are expensive to repair by hand.

## Too much when
- Nobody would read the history. "Created by", "updated by" and two time columns answer most questions.
- Only one kind of mistake matters, such as deleting. A trash folder with a time limit is simpler. See the soft-delete pattern.
- You only need to find technical faults. Use logs for that.

## Simpler option
Add one history table and write to it in the same transaction as the change. Each row has the record's type and id, the action, the changed fields with old and new values, the actor, the time, and a request id. Many frameworks have a well-known library for this, and it is the usual start. Offer no undo button at first. People can read the old value and enter it again. This stops being enough when users undo often, when a change touches many records, or when an auditor asks for proof that staff cannot alter the history.

## What most teams do
Our judgement is that ordinary teams use a library or a small table that is filled when a record is saved through the framework, and show it to staff first. Django's own admin pages keep such a list by default. A general undo button is less common, and people usually enter the old value again. We found no survey that measures this. The sign that you need more is an auditor or large customer who asks for proof, or bulk updates that do not appear in the history.

**The examples below:** NetBox follows the usual way. PostHog and Discourse built their own logs for customers and staff. MediaWiki is special, because undoing old edits is a main part of a wiki.
- Django documentation, the admin site (official docs): "The LogEntry class tracks additions, changes, and deletions of objects done through the admin interface." A widely used framework records who changed what, but only for changes made on its own admin pages. https://docs.djangoproject.com/en/6.0/ref/contrib/admin/
- Django documentation, QuerySet reference (official docs): "does not call any save() methods on your models, nor does it emit the pre_save or post_save signals" The usual hooks do not see bulk updates, so a history built on them has holes unless you add entries by hand. https://docs.djangoproject.com/en/6.0/ref/models/querysets/
- OWASP Logging Cheat Sheet (guide): "The application logs must record "when, where, who and what" for each event." A security guide used by many teams names the fields of an entry. It also asks for protection against changes and for care with personal data. https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Trusted Health, a job platform for nurses, with a Rails application, 2026:** Their history was written by Rails model hooks and missed bulk updates, migrations and raw SQL. They moved it to database triggers that also store the user and request. After more than a year it tracks 94 tables and holds roughly 30 million changes. Disk space, not speed, became the thing to watch. "We have not had a "change went unaudited" incident since IronTrail shipped." **For you:** Hooks in the framework are fine for most applications, and the authors say so. Move to triggers when bulk updates or scripts change records that matter, and leave out tables that change all the time. https://www.trustedhealth.com/technology/irontrail
- **Pydantic, makers of the Logfire monitoring product, 2026:** Triggers wrote an entry for every row of a bulk update, inside the same transaction, and this caused an incident. They moved to entries sent from application code through a Redis queue. They accept a delay of up to 30 seconds, and that a developer can forget the call. "A routine migration that should have completed in seconds ran for an unexpectedly long time in production." **For you:** Decide before the first big migration what the history does during bulk changes. Their new way gives up the rule that a change and its entry are saved together, so do not copy it if the history must serve as proof. https://pydantic.dev/articles/audit-logs-replace-database-triggers
- **Heap, a product analytics tool, 2021:** A bug in a migration script removed rows from a small but important table, and new data was delayed. The history table held the old values, so engineers put the rows back with SQL. "we were able to quickly reverse the removal of these shard metadata entries using our audit tables" **For you:** A history with old values already lets a developer undo by hand. Start with small, important tables. This was a repair by engineers, not an undo button for users. https://heap.io/blog/how-postgres-audit-tables-saved-us-from-taking-down-production

Not found: A product company that describes an undo button for users on business records, with later edits by other people. Articles on undo were about editors and drawing tools.

## Patterns in it
- [Audit Log](patterns/audit-log.md): Keeps one entry for each change with who, what, when and from where. The application only adds entries.
- [Unit of Work](patterns/unit-of-work.md): Saves the change and its entry in one transaction, so that neither exists alone.
- [Optimistic Concurrency Control](patterns/optimistic-concurrency-control.md): Lets the undo go through only if the record still has the version that the user looked at.
- [Outbox Pattern](patterns/outbox.md) (optional): Carries entries to a second, protected store without losing them after a crash.
- [Change Data Capture (CDC)](patterns/change-data-capture.md) (optional): Reads changes from the database's own log, so it also sees raw SQL. It does not know the user unless the application saves that too.
- [Event Sourcing](patterns/event-sourcing.md) (optional): Makes the list of changes the main data. This is a much larger decision, and a history for users does not need it.
- [Correlation ID Propagation](patterns/correlation-id-propagation.md) (optional): Gives all changes of one request or job the same id, so that they can be shown and undone together.
- [Least Privilege](patterns/least-privilege.md) (optional): Takes the right to change or delete entries from the application's login. Needed when the history must serve as proof.
- [Role-Based Access Control (RBAC)](patterns/rbac.md): Decides who may read the history and who may undo. Old values need the same protection as current ones.

## Related pages
- [Keep a search index in step with the database without losing or reversing changes](keep-search-in-sync-with-the-database.md)
- [Know when an item that passes through several services is finished](know-when-an-item-is-finished-across-services.md)
- [Run a long workflow that survives crashes](long-running-workflow-that-survives-crashes.md)
- [Share one database, or let each part own its data](share-a-database-or-own-the-data.md)

## How it fits together
Our summary, not evidence.
1. List the records and actions that matter, such as rights, prices, settings and content. Also decide whether reading and exporting sensitive data must be recorded.
2. Find every way to write these records, which are forms, API, imports, background jobs, admin tools, bulk updates and raw SQL. Hooks on "save" do not see bulk updates and raw SQL.
3. Read the old values inside the transaction, from the main database and not from a read copy. Write the change and the entry together. If the entry cannot be written, the change fails too. Plan for large migrations and bulk updates: one entry for each row in the same transaction can make them run far too long. Write one entry for the whole operation that names the migration and the range of rows, and keep the old values another way if you may need them. Entries written later through a queue avoid the delay, but some can be lost, so use that only where a gap is acceptable.
4. Store the actor as id and as a readable name at that time. For jobs store the person who started it, if there is one, and the job. For support staff who act as a customer store both. Never leave the actor empty without a reason.
5. Keep passwords, keys and tokens out of the entries. Write "changed" instead of the value. Do the same for personal data that is not needed.
6. Make the entries hard to change. Remove the rights to update and delete from the application's login, and let a separate login do the clean-up. If staff with full database access are part of the risk, copy the entries to a store that they do not control.
7. Show the history with names instead of ids, only the changed fields, and only what this reader may see now. Apply the same rule to search, export and report tools.
8. Undo writes a new change with its own actor and entry. It never deletes entries. Check that the entry belongs to this record, check permission as for a normal edit, and run today's validation, because old values may no longer be allowed.
9. Before an undo, compare each field with the value that the change left behind. If it is still the same, set the old value. If someone changed it later, stop and show the three values, or join them where that is safe, and let the user decide.
10. Save the undo only if the record's version is still the one that was shown. If not, show it again.
11. Say what cannot be undone. A sent email or a payment needs a new action, such as a correction or refund. A deleted record may have lost its related rows. Undoing a creation deletes the record with everything that others added to it, so ask first or refuse.
12. Set a time limit for each kind of entry, and delete old ones in small batches. Large tables are easier to clean when they are divided by month. See the next step for personal data.
13. When a person must be deleted, two places matter. Remove or replace the name of the actor. Also find the entries about this person, and erase the old and new values, such as an address, in the table, the protected copy and exports. Plan this before you make entries hard to change. An undo must not bring erased data back. See delete-a-users-data-completely.

## What must stay true
- **A saved change has an entry, and an entry belongs to a saved change.** Without unit-of-work, a crash after the change leaves a hole in the history. An entry written too early reports a change that was rolled back.
- **Every entry names a person, a job or a system, and says which.** Without a rule for actors in audit-log, changes by background jobs are missing or appear to have no author.
- **An undo never removes a later change without telling the user.** Without optimistic-concurrency-control, taking back Monday's price also removes Tuesday's correct tax rate.
- **The history shows nobody more than they may see in the record itself.** Without rbac on every way to read it, a hidden comment or old address is found through the history or a report tool.

## Tests worth having
- **Rolled back change:** Make a change and force an error before the commit. Expect: Neither the change nor an entry exists.
- **History cannot be written:** Make the insert into the history table fail. Expect: The change fails too, or an alert is raised if you decided to let it pass.
- **Every way to write:** Change the same field by form, API, import, job, bulk update and admin tool. Expect: Six entries with the right actor and the right old value.
- **Undo after a later edit:** Let A change a field, let B change it again, then undo A's change. Expect: B's value stays until the user decides.
- **Edit between showing and saving:** Open the undo page, change the record in another window, then confirm the undo. Expect: The undo is refused and the new state is shown.
- **Secrets and hidden data:** Change a password and a private comment, then search the table, the export and the report tool. Expect: No secret appears. The comment appears only to people who may read it.
- **Entry of another record:** Call the undo with the id of an entry that belongs to a record you may not see. Expect: It is refused, and no old value is shown.
- **Deleted user:** Delete a user who made changes. Expect: The entries remain and follow your rule for names.
- **Deleted customer:** Change a customer's address, delete the customer, then search the history, its copies and exports for the old address. Try to undo the change. Expect: The old address is found nowhere, and the undo does not bring it back.
- **Growth:** Fill the table with the entries of three years, then open one record's history and run the clean-up. Expect: Both finish within your time limits and normal work goes on.

## netbox-community/netbox
NetBox, a Django application where network teams keep their devices and addresses. It follows the usual way, with one history table filled by hooks on save and delete. License: Apache-2.0.

**Limits of this example:** If there is no current request, no entry is written at all. The authors recorded gaps for some background scripts. Entries hold full copies of the object before and after, which is simple but large. They are kept for 90 days by default. The undo is not part of NetBox itself.

**Code and documents:**
- The hook runs after each save. It stops when no request is known. https://github.com/netbox-community/netbox/blob/e5ccb4c98b3c/netbox/core/signals.py#L107-L120
- The entry gets the user and the id of the request, so that all changes of one request belong together. https://github.com/netbox-community/netbox/blob/e5ccb4c98b3c/netbox/core/signals.py#L165-L169
- The edit form saves inside a transaction. The hook runs during this save, so the change and the entry are saved or undone together. https://github.com/netbox-community/netbox/blob/e5ccb4c98b3c/netbox/netbox/views/generic/object_views.py#L303-L309
- When a user is deleted, the link becomes empty, but the entry and the stored user name stay. https://github.com/netbox-community/netbox/blob/e5ccb4c98b3c/netbox/core/models/change_logging.py#L32-L43
- A clean-up job finds entries that are older than the limit. https://github.com/netbox-community/netbox/blob/e5ccb4c98b3c/netbox/core/jobs.py#L132-L139

**What the authors wrote** (the part after the quote is our reading):
- 2025-11-06 (issue, comment): "NetBox enqueues the job without passing the originating" A script started by a rule changed a record, and the history showed nothing. The job did not receive the request, and the hook depends on it. The issue was closed later in the same month. https://github.com/netbox-community/netbox/issues/20743#issuecomment-3499353785
- 2026-11-04 (issue): "The diff shows the whole object as new." Several parts of the code saved a record without first noting its old state. The report adds that a separate extension could not take such changes back. The code we read now loads the old state from the database when it is missing. https://github.com/netbox-community/netbox/issues/23617
- 2026-07-16 (issue, comment): "largely defeats the purpose of retaining a change history" A user asked to remove names after one year and keep the changes for three. The maintainer refused to build it in. Privacy rules and proof can pull in different directions, so decide this early. https://github.com/netbox-community/netbox/issues/22688#issuecomment-4994790244

## PostHog/posthog
PostHog, a product analytics application in Django. Customers can read an activity log of changes. License: MIT, except for the ee directory.

**Limits of this example:** By default the entry is written just after the commit, not in the same transaction. A failure is reported and counted, but the change stays. So the history can miss an entry after a crash. A strict mode exists in the function that we read.

**Code and documents:**
- The other choice and its reason. A problem with the history must not make the user's request fail. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/models/activity_logging/activity_log.py#L977-L1005
- The list of writes that hooks do not see, and the rule to write entries by hand there. https://github.com/PostHog/posthog/blob/91bf421c3992/docs/internal/activity-logging.md#L206-L218
- Changes by jobs are marked as made by the system, and can name the job. https://github.com/PostHog/posthog/blob/91bf421c3992/docs/internal/activity-logging.md#L224-L229

**What the authors wrote** (the part after the quote is our reading):
- 2026-09-02 (pull request, merged): "the audit row is written before the product row commits, so it survives a rollback" For products with their own database, the history could tell of changes that never happened. The function can now wait for the right database's commit. https://github.com/PostHog/posthog/pull/93107
- 2026-08-13 (pull request, merged): "Anyone who can run SQL reads their organization's whole audit history" The normal pages hid some entries, but a second way to read the same table did not. The rules for time limits and visibility now apply there too. https://github.com/PostHog/posthog/pull/82573

## discourse/discourse
Discourse, a forum application in Ruby on Rails. Staff can take a post back to an earlier version. License: GPL-2.0.

**Limits of this example:** The code sets each changed field back to its old value. In the lines we read it does not look for later edits, so going back to an old version also replaces them. They stay in the history. Only staff can do it. Deleting old versions is all or nothing for a post.

**Code and documents:**
- Permission is checked for the old version and for the post. Then the old text is taken from the stored change. https://github.com/discourse/discourse/blob/6693a3b5545d/app/controllers/posts_controller.rb#L629-L651
- The undo goes through the normal edit code with the current user and a reason, and reports validation errors. https://github.com/discourse/discourse/blob/6693a3b5545d/app/controllers/posts_controller.rb#L668-L677
- People with a special right can delete all old versions of a post for ever, for example when they hold private data. The deletion itself is recorded in the staff log. https://github.com/discourse/discourse/blob/6693a3b5545d/app/controllers/posts_controller.rb#L549-L570

**What the authors wrote** (the part after the quote is our reading):
- 2016-03-10 (pull request, merged): "reverting a post will create a new revision" From the start, going back was a new entry and not a deletion of entries. https://github.com/discourse/discourse/pull/4070
- 2026-11-04 (pull request, merged): "This change redacts those names in" This concerns the log of staff actions. Full names inside old entries were shown to moderators although names were switched off. They are now hidden when entries are read, also in the export. Free text in entries makes such rules hard. A follow-up was needed for names with line breaks. https://github.com/discourse/discourse/pull/45592

## wikimedia/mediawiki
MediaWiki, the software behind Wikipedia, in PHP. An earlier edit can be undone also when others edited later, if they did not change the same place. License: GPL-2.0-or-later.

**Limits of this example:** This is far more than most applications need. Joining changes works because pages are text with lines. For a price or a setting there is nothing to join. The code here is a special form of undo. The normal edit page has its own code.

**Code and documents:**
- If nothing changed since, the old text comes back. Otherwise the program tries to remove only the one edit from the current text. https://github.com/wikimedia/mediawiki/blob/240d3c848479/includes/Content/ContentHandler.php#L1029-L1036
- If later edits touch the same place, the undo stops with an error. https://github.com/wikimedia/mediawiki/blob/240d3c848479/includes/Actions/McrUndoAction.php#L266-L277
- When the user confirms, the program checks that the page is still the version that was shown, and then checks permission. https://github.com/wikimedia/mediawiki/blob/240d3c848479/includes/Actions/McrUndoAction.php#L388-L402

**What the authors wrote** (the part after the quote is our reading):
- 2020-07-28 (commit): "the user can set the edit's content to anything, while still marking the edit with the mw-undo change tag" Users could start an undo, type something else, and the history still called it an undo. Now only an unchanged result is marked so. https://github.com/wikimedia/mediawiki/commit/a1e9038a6872
- 2021-12-08 (commit): "SECURITY: Fix permissions checks in undo actions" Two faults. By trying revision numbers, people could read pages of a private wiki, because the code no longer checked that the revision belonged to the page. The newer undo action also saved without checking the right to edit. https://github.com/wikimedia/mediawiki/commit/7b0c94fb0be4

## Lessons
- Decide what happens when the history cannot be written. NetBox's forms undo the change as well. PostHog keeps the change and reports the missing entry. For proof to auditors, the first is safer.
- Background work is where the actor gets lost. NetBox wrote nothing for some scripts. PostHog marks such entries as made by the system.
- Hooks on save are convenient but blind to bulk updates. PostHog lists these cases in writing and asks for entries by hand.
- Undo is a normal edit with old values. It needs the same permission, validation and entry. MediaWiki had a security fix in exactly this place.
- The history is a second copy of your data. It must be possible to erase personal data in it. Discourse can delete a post's old versions, and NetBox refused to remove names earlier than entries. PostHog and Discourse both had to close ways to read more in it than in the application.

## What this does not show
No example here protects entries against its own database administrators, and none proves to an auditor that nothing was changed. None shows how to erase one person's data from all entries. None compares the cost of storing full copies with storing only changed fields. We found no measurements of growth. The flow, invariants, tests and the advice on database rights, retention and personal data are our own. They are not legal advice. We read the code and did not run it.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/show-who-changed-what-and-undo-it/
