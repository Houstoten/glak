# Keep an application usable without a connection and send the changes later

Let people read and change their data in a mobile or web application without a connection, and bring the changes to the server later without losing or repeating them.

## In short

**Usual way:** Most applications need the server and at most show the last loaded data offline. This is our judgement; we found no survey. Where changes are allowed offline, Android's guide describes a local database, a queue and "last write wins" as the common simple way. You need more when two devices change the same text, or when users report lost changes.

**Simpler option:** Store the last loaded data on the device and show it without a connection, with its age. Keep unfinished form text on the device too, but switch the send button off until the connection returns. This gives most of the comfort without any conflicts. Add a queue of changes when people must finish work offline, and start with simple changes such as adding a note, not with everything.

**Too much when:** The application is used at a desk with a good connection. A clear error and kept form fields are enough. Every action needs a fresh answer from the server, such as a payment or a seat reservation.

**Traps:**
- **The user sees "saved" only after the change is stored on the device.** outbox. The application closes a second later, and the text is gone.
- **A change that is sent twice takes effect once.** The answer was lost in a tunnel, and the same expense appears twice.
- **A newer version on the server is not replaced without notice.** An old phone comes online and deletes a paragraph written yesterday on a laptop.
- **A deleted record does not come back.** A tablet that was offline uploads the deleted note as new.

**Try first:** Change a record offline, wait for "saved", end the application by force and open it again. Expect: The change is there and still waits to be sent.

**Sources:**
- Android developers, build an offline-first app: "For mobile apps, a common approach is" https://developer.android.com/topic/architecture/data-layer/offline-first
- Trello, a product for task boards, now part of Atlassian. Written by a developer of the Android app, 2017: They store each offline change of a field and send the changes in order, each with an id from the device so that a repeat has no effect. If two people change a field, the last one wins, which was good enough except for long texts. A change that the server finally refuses is dropped. https://www.atlassian.com/blog/how-we-build/sync-failure-handling
- nextcloud/notes-android: Each note has a state such as "edited here" or "deleted here". The state decides what is sent. An error leaves the note waiting. https://github.com/nextcloud/notes-android/blob/8f9c5042f44e/app/src/main/java/it/niedermann/owncloud/notes/persistence/NotesServerSyncTask.java#L122-L145
- laurent22/joplin: If two versions cannot be merged, the local text is kept as a separate note for the user. https://github.com/laurent22/joplin/blob/965e40af9a84/packages/lib/services/synchronizer/utils/handleConflictAction.ts#L140-L175
- Expensify/App: The team has a written list of behaviours. Some forms cannot be sent offline, but the typed data is kept. https://github.com/Expensify/App/blob/c87eaed73783/contributingGuides/philosophies/OFFLINE.md#L103-L115

## Fits when
- People use the application where the connection is weak or missing, such as in trains, basements or abroad.
- Losing typed text or a photo because a request failed would be a real loss.
- One person uses several devices, or several people change the same records.

## Too much when
- The application is used at a desk with a good connection. A clear error and kept form fields are enough.
- Every action needs a fresh answer from the server, such as a payment or a seat reservation.
- People only read. Storing the last loaded data on the device is much simpler than sending changes.

## Simpler option
Store the last loaded data on the device and show it without a connection, with its age. Keep unfinished form text on the device too, but switch the send button off until the connection returns. This gives most of the comfort without any conflicts. Add a queue of changes when people must finish work offline, and start with simple changes such as adding a note, not with everything.

## What most teams do
Most applications need the server and at most show the last loaded data offline. This is our judgement; we found no survey. Where changes are allowed offline, Android's guide describes a local database, a queue and "last write wins" as the common simple way. You need more when two devices change the same text, or when users report lost changes.

**The examples below:** Nextcloud Notes follows the usual simple way and shows its price. Joplin keeps both versions because its users work on several devices, and Expensify needs an ordered queue because its server decides about expenses.
- Android developers, build an offline-first app (official docs): "For mobile apps, a common approach is" The guide names "last write wins" as the common approach, asks for reading offline at least, and keeps actions such as a bank transfer online. https://developer.android.com/topic/architecture/data-layer/offline-first
- MDN, Background Synchronization API (official docs): "does not work in some of the most widely-used browsers" A web application cannot rely on sending in the background and must also send while it is open. https://developer.mozilla.org/en-US/docs/Web/API/Background_Synchronization_API
- WebKit, updates to storage policy (official docs): "WebKit normally evicts data on an origin basis" The browser engine of Safari may delete all stored data of a site, so unsent changes should not wait there for long. https://webkit.org/blog/14403/updates-to-storage-policy/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Trello, a product for task boards, now part of Atlassian. Written by a developer of the Android app, 2017:** They store each offline change of a field and send the changes in order, each with an id from the device so that a repeat has no effect. If two people change a field, the last one wins, which was good enough except for long texts. A change that the server finally refuses is dropped. "Just getting data to sync was orders of magnitude harder than conflict resolution." **For you:** Spend your time first on the queue, repeats and errors, and use "last change wins" for simple fields. Do not copy the silent drop. Tell the user which change failed and keep the text. https://www.atlassian.com/blog/how-we-build/sync-failure-handling
- **Trello, a product for task boards, now part of Atlassian. Written by a developer of the Android app, 2017:** Records made offline have no server id yet. They first replaced local ids after the sync, which was slow and easy to get wrong. Then they tried to store pairs of ids everywhere, which meant changing too much code. In the end the app uses only local ids, and one layer translates them when it talks to the server. "we wasted a lot of time determining how infeasible they were" **For you:** In a new product, let the device create the final id, such as a UUID, and avoid the problem. If an old server insists on its own ids, translate them in one place only. https://www.atlassian.com/blog/how-we-build/sync-two-id-problem
- **Notion, a product for shared documents, 2025:** They already kept data on the device for speed, but it could be incomplete. For offline use they had to track why each page is kept and download everything it needs. A page that may be incomplete cannot be opened offline. Pages kept offline also moved to a data type that can merge edits. "This cache was best-effort: It didn't have guarantees about which records would be available or for how long." **For you:** A cache is not an offline store. Let users mark what they need offline, and show only what is complete. https://www.notion.com/blog/how-we-made-notion-available-offline

## Patterns in it
- [Offline-First Architecture](patterns/offline-first.md): Lets the screen read from a store on the device. The network only updates that store.
- [Outbox Pattern](patterns/outbox.md): Saves each change and the order to send it together on the device. It is sent later by a separate step.
- [Idempotent Operations](patterns/idempotent-operations.md): Gives each change an id made on the device, so that sending it twice has the effect of sending it once.
- [Optimistic Concurrency Control](patterns/optimistic-concurrency-control.md) (optional): Sends the version that the change was based on. The server can then notice that somebody else was faster. Needed when two devices or people can change the same record and a lost text matters.
- [Optimistic UI Updates](patterns/optimistic-ui-updates.md) (optional): Shows a change at once, marked as "not sent yet", and takes it back or marks it if the server refuses.
- [Soft Delete](patterns/soft-delete.md): Keeps a mark for each deleted record until the deletion has reached the server and the other devices.
- [Retry](patterns/retry.md): Repeats a failed sending with growing pauses. After a final refusal it stops and tells the user.
- [API Versioning](patterns/api-versioning.md): Lets the server still accept changes from an application that was offline or not updated for weeks.
- [Reconciliation](patterns/reconciliation.md) (optional): Compares device and server from time to time and repairs differences that single changes missed.
- [Service Worker Caching](patterns/service-worker-caching.md) (optional): Keeps the files of a web application in the browser, so that the page itself opens offline.
- [Leader Election](patterns/leader-election.md) (optional): Lets only one of several open browser tabs send the queue.
- [Conflict-Free Replicated Data Type](patterns/crdt.md) (optional): Merges changes from many devices with a data type made for it. Consider it for text that people edit together, not for ordinary records.

## Related pages
- [Let several people edit the same document at the same time](edit-one-document-together.md)
- [Delete everything about a user or customer, in every store, and be able to show it](delete-a-users-data-completely.md)
- [Keep a copy of your data in another team's or company's system up to date](keep-a-copy-in-another-system-up-to-date.md)
- [Keep a search index in step with the database without losing or reversing changes](keep-search-in-sync-with-the-database.md)

## How it fits together
Our summary, not evidence.
1. Decide for each action whether it is allowed offline. Refuse actions that move money, take a limited item, change rights or need a fresh answer.
2. Read the screen from the local store. Show when the data was last updated.
3. On a change, write the new value and an entry in the queue in one local transaction. Tell the user that it is saved only after that. Give new records an id on the device. Copy photos and files into the storage of the application first, because the system may delete a temporary file.
4. Show that the change is waiting. Join changes that cancel each other, such as a new comment that was deleted before it was sent. Do not join or change an entry that is being sent.
5. When the connection is back, let one sender work through the queue. Keep the order for changes that depend on each other.
6. Send the id of the change and the base version. The server must remember these ids for longer than a device may stay offline. The server checks rights and rules again, because they may have changed.
7. Remove an entry only after the server has confirmed it. If the user changed the record again meanwhile, keep that newer change waiting. On a network or server error, wait and repeat, and never drop the entry because of a number of attempts. On a final refusal, keep the user's text and explain the problem.
8. If the version does not fit, use the rule chosen for this data. Take the last change for simple settings, merge separate parts, and keep both versions of written text.
9. Then load the changes of others, including deletions. Do not overwrite a local change that has not been sent.
10. On an update of the application, convert the local store and the waiting entries too, or send them in the old form. If the conversion fails, keep the old store; do not start with an empty one.
11. An expired login is not a logout. Keep the queue and ask the user to sign in again. On logout, say how many changes are waiting. Send them, keep them locked for the same account, or delete them with consent. Never send them for the next user.
12. In a browser, ask for lasting storage ("navigator.storage.persist") and show unsent changes clearly, because the browser may refuse and later delete all data of the site.

## What must stay true
- **The user sees "saved" only after the change is stored on the device.** outbox. The application closes a second later, and the text is gone.
- **A change that is sent twice takes effect once.** The answer was lost in a tunnel, and the same expense appears twice.
- **A newer version on the server is not replaced without notice.** An old phone comes online and deletes a paragraph written yesterday on a laptop.
- **A deleted record does not come back.** A tablet that was offline uploads the deleted note as new.
- **Changes that depend on each other arrive in order.** outbox. An edit arrives before the record it belongs to and is refused.
- **A change that was finally refused stays visible to its author.** retry. The entry disappears after the last attempt, and nobody knows that the work never arrived.
- **Waiting changes belong to one account.** outbox. The next person signs in on the same tablet, and foreign comments are posted in that name.

## Tests worth having
- **Closed at once:** Change a record offline, wait for "saved", end the application by force and open it again. Expect: The change is there and still waits to be sent.
- **Lost answer:** Let the server store a new record but drop its answer. Then let the device repeat. Expect: There is one record.
- **Two devices:** Change the same text offline on two devices. Connect one, then the other. Expect: The chosen rule is applied. For written text, both versions can be found.
- **Deleted and changed:** Delete a record on one device and change it offline on another. Expect: The result follows a written rule, and the changed text is not lost without notice.
- **Old application:** Leave changes in the queue, update server and application, then connect. Expect: The changes arrive, or the user is asked to update and keeps the text.
- **Final refusal:** Take away the user's rights while a change waits. Expect: The server refuses it. The user sees which change failed, and later entries are not blocked for ever.
- **Logout with waiting changes:** Sign out offline with two unsent changes and sign in as another user. Expect: The application warned before. Nothing is sent for the second user, who also cannot read it.
- **Empty answer from the server:** Let the server return an empty list by mistake, without an error. Expect: The device does not delete all its data.

## nextcloud/notes-android
Notes application for Android that stores notes on the device and in a Nextcloud server, written in Java and Kotlin. License: GPL-3.0.

**Limits of this example:** This is the usual simple way, a local database with a state for each note, where the last change wins. The price is known. An edit from the phone can replace a newer text on the server, because the request does not ask the server to compare versions. We also conclude from the code, without a test or a report, that a repeated creation could make a second note. In the files linked here, we saw no id from the device that the server could compare. A synced note that is missing in the list from the server is removed from the device; in the file that does this, RemoteNotesMerger.kt, we saw no check for an empty list.

**Code and documents:**
- Each note has a state such as "edited here" or "deleted here". The state decides what is sent. An error leaves the note waiting. https://github.com/nextcloud/notes-android/blob/8f9c5042f44e/app/src/main/java/it/niedermann/owncloud/notes/persistence/NotesServerSyncTask.java#L122-L145
- A deletion is first sent and only then removed from the device. If the server no longer has the note, that is also a success. https://github.com/nextcloud/notes-android/blob/8f9c5042f44e/app/src/main/java/it/niedermann/owncloud/notes/persistence/NotesServerSyncTask.java#L195-L217
- Data from the server replaces a local note only if that note has no unsent change. https://github.com/nextcloud/notes-android/blob/8f9c5042f44e/app/src/main/java/it/niedermann/owncloud/notes/persistence/dao/NoteDao.java#L188-L193
- The edit request has no version condition, such as the "If-Match" header. The old version mark (ETag) is only a field in the note that is sent. Issue 1846 below shows the effect. https://github.com/nextcloud/notes-android/blob/8f9c5042f44e/app/src/main/java/it/niedermann/owncloud/notes/persistence/sync/NotesAPI_1_0.java#L45-L46

**What the authors wrote** (the part after the quote is our reading):
- 2023-07-19 (issue): "It's possible to lose content that's already been updated on the server" A user describes in seven steps how an offline edit replaces a newer text. Others confirm it. https://github.com/nextcloud/notes-android/issues/1846
- 2024-09-09 (issue, comment): "actual conflict resolution is a huge amount of work" A developer explains that the last change has always won in this application. The issue was closed in favour of the older issue 161, which was open when we checked. https://github.com/nextcloud/notes-android/issues/1846#issuecomment-2337715129
- 2026-11-20 (pull request, merged): "which deletes unsynced notes" The only advice for a lost login had been to remove the account and add it again. A button for new access was added, so that waiting notes can stay. https://github.com/nextcloud/notes-android/pull/3401

## laurent22/joplin
Notes application for computers and phones that can store its data on many kinds of servers, written in TypeScript. License: AGPL-3.0, except for some folders such as the server.

**Limits of this example:** Only notes and attachments get special care in a conflict; for other items the version on the server wins. The same holds for small changes to a note, such as marking a task as done. If the remote note was deleted, the local text is kept as a conflict note. All devices must be able to read the newest data format, so one updated device can stop the others until they are updated.

**Code and documents:**
- If two versions cannot be merged, the local text is kept as a separate note for the user. https://github.com/laurent22/joplin/blob/965e40af9a84/packages/lib/services/synchronizer/utils/handleConflictAction.ts#L140-L175
- Merging needs the last version that both sides shared. Without it, the user gets both texts. https://github.com/laurent22/joplin/blob/965e40af9a84/packages/lib/services/synchronizer/utils/handleConflictAction.ts#L93-L105
- The shared data names the oldest version that may sync. An older application stops with a message and does not damage new fields. https://github.com/laurent22/joplin/blob/965e40af9a84/packages/lib/services/synchronizer/syncInfoUtils.ts#L820-L832
- Before missing items are treated as deleted, the program checks that the storage place is still the right one. This protection belongs to a setting called "failsafe". https://github.com/laurent22/joplin/blob/965e40af9a84/packages/lib/Synchronizer.ts#L1166-L1171

**What the authors wrote** (the part after the quote is our reading):
- 2026-09-06 (pull request, merged): "the changes that can be merged are added to both the conflict note" Changes in different parts of a note are now merged. A separate conflict note appears only if both sides changed the same place. https://github.com/laurent22/joplin/pull/16023
- 2026-02-20 (pull request, merged): "Then the recreation change would be ignored and the folder would be deleted." A folder was deleted and created again. Applying the two changes wrongly led to false conflicts, so the order of deletions matters. https://github.com/laurent22/joplin/pull/14388
- 2026-08-20 (pull request, merged): "any users that update the desktop app will be unable to sync on iOS" The new data format would have shut out phones whose update was still being reviewed. The older version learned to read the new format first. https://github.com/laurent22/joplin/pull/15889

## Expensify/App
Expense and chat application for phones and browsers, written in TypeScript with React Native. License: MIT.

**Limits of this example:** It chose differently. The server decides, and the device keeps an ordered queue of requests instead of comparing records. An upload that is running when the application closes can be lost. After the last failed attempt the request is dropped; the screen shows an error only where the feature supplies one. A normal logout clears the queue.

**Code and documents:**
- The team has a written list of behaviours. Some forms cannot be sent offline, but the typed data is kept. https://github.com/Expensify/App/blob/c87eaed73783/contributingGuides/philosophies/OFFLINE.md#L103-L115
- Requests keep their order. If one is sent twice, the server recognises it. https://github.com/Expensify/App/blob/c87eaed73783/contributingGuides/SEQUENTIAL_QUEUE.md#L128-L132
- A comment that was written and deleted offline is taken out of the queue. Neither request is sent. https://github.com/Expensify/App/blob/c87eaed73783/src/libs/actions/RequestConflictUtils.ts#L244-L282
- After a forced logout, waiting requests return only for the same account. For another account they are deleted. https://github.com/Expensify/App/blob/c87eaed73783/src/libs/actions/sendOrDeleteRequestsKeptOnSAMLSignOut.ts#L14-L33

**What the authors wrote** (the part after the quote is our reading):
- 2026-11-05 (issue): "were still waiting to upload when this happened" The report counts 1,420 receipts from 780 people in one week that were waiting when a company login ended and the device was cleared. Pull request 106393 then kept them for the same account. https://github.com/Expensify/App/issues/106150
- 2022-04-29 (pull request, merged): "That is bad because requests happen out of order." A request that needed a new login was moved behind the others. Now the queue waits for the login. https://github.com/Expensify/App/pull/8742
- 2026-03-18 (pull request, merged): "If the app crashes mid-flight, the ongoing request is lost" The queue on the disk could be behind the one in memory. This correction was taken back a day later because of new errors, and came back with more changes in pull request 85920. https://github.com/Expensify/App/pull/84622

## Lessons
- Decide per action what works offline. Expensify writes this down and blocks forms that move money.
- Choose the conflict rule per kind of data. "Last change wins" is simple and loses text (Nextcloud Notes); keeping both versions costs the user some work (Joplin).
- Treat a deletion as a change that must be delivered, and never read a missing or empty list as "delete all".
- Plan for old applications before the data format changes (Joplin).
- Test logout, expired logins and the end of the application while changes are waiting. Expensify found losses in each of these areas.

## What this does not show
We read the code and did not run it. An id from the device for every change, one local transaction for value and queue, a warning at logout, a visible final refusal, repeating without a limit and copying files first are our advice; no example shows all of them. A web application has extra limits. Browsers may delete stored data, and sending in the background does not work in all of them, so also send when the page is open. Removing the application or losing the device loses every unsent change. Data on a device can be read by others who hold it; use the storage protection of the system. Related pages are "edit-one-document-together" for text with many authors, "prevent-double-booking-and-lost-edits" for versions on the server and "structure-a-mobile-app" for the code.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/work-offline-and-sync-later/
