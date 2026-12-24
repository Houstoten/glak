# Let several people edit the same document at the same time

Let several people edit the same document at once without losing anybody's changes, also after a lost connection.

## In short

**Usual way:** Most business applications do not merge live edits. They check a version number on save, which common database libraries support, or show that another person is editing, as WordPress does. Teams that need live editing usually take a ready library such as Yjs, or the collaboration part of their editor, and do not write the merge themselves. That is our judgement. You need it when people often change the same text at the same moment.

**Simpler option:** Keep one version number for each document. Send it with every save, and refuse the save if the number has changed. Show the user both versions and let them choose. Save a draft in the browser too. Move to live editing when people often meet this message. For live editing, start with a ready part: the collaboration extension of your editor, a library such as Yjs with its server, or a hosted service. Build your own only when none of them fits. Teams disagree here: some report that Yjs worked badly with their editor or that the history grew too large. Try cursors, undo, comments and a document with a long history in a small test first. For forms, boards and drawings, keeping the last value of each field is often enough.

**Too much when:** People edit one after another. A lock with a visible name, or a "this page has changed" message, is enough. The page is a form with separate fields. Save each field alone and check its version.

**Traps:**
- **All open copies become the same after everybody has received the same edits.** crdt (or operational-transformation). Two people look at the same page and see different text, and nobody gets an error.
- **An unsent edit is kept until the server has confirmed it.** optimistic-ui-updates with a list of unsent edits. Sending fails once and the edit is forgotten. The user still sees the sentence on the screen, but nobody else ever gets it.
- **An edit that is sent twice changes the document once.** After a short network failure, a sentence appears twice.
- **A returning client receives every edit it missed, or a new full state.** The page looks fine after sleep mode but lacks a paragraph that a colleague wrote.

**Try first:** Let two clients insert different words at the same position while messages are delayed, then deliver everything. Expect: Both words exist, and both clients and the server show the same text.

**Sources:**
- Ruby on Rails API, optimistic locking: "Optimistic locking allows multiple users to access the same record for edits, and assumes a minimum of conflicts with the data." https://api.rubyonrails.org/classes/ActiveRecord/Locking/Optimistic.html
- Figma, a design tool in the browser, 2019: Several people edit one drawing. The server keeps the last value of each property of each object, so changes to different properties never conflict. They took ideas from CRDTs, which merge without a server, but did not use a complete one. https://www.figma.com/blog/how-figmas-multiplayer-technology-works/
- ether/etherpad: The server adjusts an edit to every version accepted since the edit's base. An edit that was already stored becomes an empty change. https://github.com/ether/etherpad/blob/624dc87ebd31/src/node/handler/PadMessageHandler.ts#L1106-L1127
- nextcloud/text: Sent edits leave the outbox only if they are still the same data that was sent. A newer edit stays. https://github.com/nextcloud/text/blob/e6961d8e856d/src/services/Outbox.ts#L78-L95
- excalidraw/excalidraw: The higher version of a shape wins. For equal versions, a random number stored with the shape decides, so every client chooses the same one. A shape that is being created or resized stays local. https://github.com/excalidraw/excalidraw/blob/c2afe49b0c37/packages/excalidraw/data/reconcile.ts#L23-L46

## Fits when
- Two or more people often change the same text, drawing or board at the same moment and want to see each other's work.
- People keep typing while the network drops for seconds or minutes.
- A lost sentence or shape is a real problem, because nobody may notice it.

## Too much when
- People edit one after another. A lock with a visible name, or a "this page has changed" message, is enough.
- The page is a form with separate fields. Save each field alone and check its version.
- Many people read and only one writes.

## Simpler option
Keep one version number for each document. Send it with every save, and refuse the save if the number has changed. Show the user both versions and let them choose. Save a draft in the browser too. Move to live editing when people often meet this message. For live editing, start with a ready part: the collaboration extension of your editor, a library such as Yjs with its server, or a hosted service. Build your own only when none of them fits. Teams disagree here: some report that Yjs worked badly with their editor or that the history grew too large. Try cursors, undo, comments and a document with a long history in a small test first. For forms, boards and drawings, keeping the last value of each field is often enough.

## What most teams do
Most business applications do not merge live edits. They check a version number on save, which common database libraries support, or show that another person is editing, as WordPress does. Teams that need live editing usually take a ready library such as Yjs, or the collaboration part of their editor, and do not write the merge themselves. That is our judgement. You need it when people often change the same text at the same moment.

**The examples below:** Nextcloud Text uses the Yjs library, which is the usual way for live text. Etherpad has its own merge code, and Excalidraw can use a simpler rule because a drawing has separate shapes.
- Ruby on Rails API, optimistic locking (official docs): "Optimistic locking allows multiple users to access the same record for edits, and assumes a minimum of conflicts with the data." A widely used framework has the version check built in. https://api.rubyonrails.org/classes/ActiveRecord/Locking/Optimistic.html
- WordPress developer reference, wp_check_post_lock (official docs): "Determines whether the post is currently being edited by another user." A widely used publishing system has a lock that tells an editor about another person. https://developer.wordpress.org/reference/functions/wp_check_post_lock/
- Yjs documentation (official docs): "automatically merge without merge conflicts" A ready library does the merging, so that an application does not have to. https://docs.yjs.dev/

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Figma, a design tool in the browser, 2019:** Several people edit one drawing. The server keeps the last value of each property of each object, so changes to different properties never conflict. They took ideas from CRDTs, which merge without a server, but did not use a complete one. "Since Figma is centralized (our server is the central authority), we can simplify our system by removing this extra overhead" **For you:** For drawings, boards and forms, the last value per property is often enough when a server decides the order. Two people who edit the same text need more. https://www.figma.com/blog/how-figmas-multiplayer-technology-works/
- **Cinapse, planning software for film and TV production, 2025:** They built their planning app on the CRDT library Automerge. Files that were edited for months kept a huge history and reached the 4 GB memory limit, and servers cost about 1,000 dollars a month for some large customers. They moved to records in a database with a sync service, and hosting costs fell by 66%. "the per-character tracking done by CRDTs was not necessary for our use case" **For you:** Choose the unit of merging before the library. If people change fields and not long text, sync rows through your database. Test with a document that has a year of history. The author sells something here: The article is on the site of PowerSync, the sync product they moved to. https://powersync.com/blog/why-cinapse-moved-away-from-crdts-for-sync
- **Moment, a document editor for teams, 2026:** They tried the popular library Yjs in their text editor. They report that its link to their editor rebuilt the document on every key press and disturbed cursors, undo and comments. They chose a simpler method where one server puts all edits in order. "even a minor bug in the "simple" implementation with prosemirror-collab will stretch you to the absolute edge of your sanity" **For you:** This disagrees with the usual advice to start with Yjs. If you have one server, look at your editor's own collaboration module too, and try cursors, undo and comments in a small test first. https://www.moment.dev/blog/lies-i-was-told-pt-2

## Patterns in it
- [Conflict-Free Replicated Data Type](patterns/crdt.md): Merges edits made at the same time, in any order, into the same result on every device. If one server orders all edits, operational-transformation is an equal substitute.
- [Operational Transformation](patterns/operational-transformation.md) (optional): The other way to merge. The server puts edits in one order, and each new edit is adjusted to the edits that came before it. Choose this or a CRDT, not both.
- [WebSocket](patterns/websocket.md): Carries edits in both directions with little delay. Polling is a slower substitute and needs the same rules.
- [Optimistic UI Updates](patterns/optimistic-ui-updates.md): Shows the user's own edit at once and keeps it marked as unsent until the server confirms it.
- [Idempotent Operations](patterns/idempotent-operations.md): Lets a client send an edit again after a lost answer without applying it twice.
- [Resumable Event Stream](patterns/resumable-event-stream.md): Numbers the accepted edits, so that a returning client can ask for everything after the last number it applied.
- [Snapshot Then Subscribe](patterns/snapshot-then-subscribe.md): Joins the loaded document and the live edits without a gap when somebody opens the page.
- [Atomic Read-Modify-Write](patterns/atomic-read-modify-write.md): Makes sure two saves of the same document cannot both start from the same old state and overwrite each other.
- [Subscription Authorization](patterns/subscription-authorization.md): Checks who may read and who may write, also for a connection that was opened earlier.
- [Offline-First Architecture](patterns/offline-first.md) (optional): Stores unsent edits on the device, so that they survive a closed tab and a long time without network.
- [Soft Delete](patterns/soft-delete.md) (optional): Keeps a marker for a deleted item, so that an older copy from another device does not bring it back.

## Related pages
- [Keep an application usable without a connection and send the changes later](work-offline-and-sync-later.md)
- [Show changes in open browser tabs at once, without gaps after a lost connection](push-live-updates-to-browsers.md)
- [Talk with a voice assistant in real time](talk-with-a-voice-assistant-in-real-time.md)
- [Choose how application data reaches a warehouse for reports](move-app-data-to-a-warehouse.md)

## How it fits together
Our summary, not evidence.
1. Open the document. Load a saved state together with its number, and receive all edits after that number.
2. When the user types, change the local copy at once, give the edit its own id, and put it in a list of unsent edits.
3. Send the waiting edits with the number they are based on. Keep them in the list until the server confirms them.
4. On the server, check the right to write for every edit, and save it only to the document that was checked. Stop sending to people who lost the right to read. Then handle the edits of one document in order or merge them in one transaction.
5. Merge the edit with everything accepted since its base. If it was already accepted, confirm it again and change nothing.
6. Save the accepted edit with the next number before confirming it. Then send it to the other people.
7. On each device, merge the incoming edit with the local unsent edits, so that neither side replaces the other.
8. After a lost connection, first fetch the edits that were missed, then send the unsent ones. Wait a random moment first, so that all clients do not return together.
9. If a client finds a gap in the numbers, it stops applying edits and asks for the missing ones or for the full state.
10. From time to time, save a compact state so that opening stays fast. Build it from accepted edits, and never replace a newer state with an older one.

## What must stay true
- **All open copies become the same after everybody has received the same edits.** crdt (or operational-transformation). Two people look at the same page and see different text, and nobody gets an error.
- **An unsent edit is kept until the server has confirmed it.** optimistic-ui-updates with a list of unsent edits. Sending fails once and the edit is forgotten. The user still sees the sentence on the screen, but nobody else ever gets it.
- **An edit that is sent twice changes the document once.** After a short network failure, a sentence appears twice.
- **A returning client receives every edit it missed, or a new full state.** The page looks fine after sleep mode but lacks a paragraph that a colleague wrote.
- **Nothing is lost between loading the document and joining the live edits.** A person who opens a busy page sees garbled text or misses the newest line.
- **Saving merges with the stored document and does not replace it.** Two people save in the same second, and one person's work is missing the next day.
- **A person without the right to write cannot change the document over an open connection.** Somebody whose access was removed can still change the text in an old tab.

## Tests worth having
- **Two edits in one place:** Let two clients insert different words at the same position while messages are delayed, then deliver everything. Expect: Both words exist, and both clients and the server show the same text.
- **Lost confirmation:** Drop the connection after the server has saved an edit and before the client hears about it. Reconnect. Expect: The edit exists once, and the client no longer shows it as unsent.
- **Work during a disconnect:** Cut one client's network, edit on both sides, then connect again and touch nothing. Expect: All edits appear on both sides without another key press.
- **Closed tab:** Edit without network, close the tab, and open the document again later with network. Expect: The edits are still there, or the user was warned before closing.
- **Missing edit:** Remove one message from the stream to one client. Expect: The client notices, asks for the missing part and ends with the same document. It does not save its incomplete copy over the good one.
- **Two saves together:** Let two clients save different changes in the same moment. Expect: The stored document contains both changes.
- **Document switched during a check:** Send an edit for a document you may write. While the server checks it, open a read-only document over the same connection. Expect: The edit goes to the first document or is refused. The read-only document does not change.
- **Return after a deletion:** Delete an item on one device while another device is without network for longer than deletion markers are kept. Expect: The item stays deleted, or the late client is asked to load the full state.

## ether/etherpad
Open-source text editor for many people at once, written in TypeScript. It uses operational transformation. License: Apache-2.0.

**Limits of this example:** There is no work without network. The editor is locked while the page reconnects, and after five failed attempts it reports a disconnect. In the code we read, unsent edits are kept only in the open page. A repeated edit is recognised by the same author and the same content, not by its own id, so two tabs of one author that make the same edit at the same time could be counted as one; this is our reading. If a client finds a gap in the numbers, it writes a warning and ignores the message instead of loading the document again. The queue for each pad lives in one server process.

**Code and documents:**
- The server adjusts an edit to every version accepted since the edit's base. An edit that was already stored becomes an empty change. https://github.com/ether/etherpad/blob/624dc87ebd31/src/node/handler/PadMessageHandler.ts#L1106-L1127
- Edits go through one queue for each document. The queue also keeps the document for which the write was allowed. https://github.com/ether/etherpad/blob/624dc87ebd31/src/node/handler/PadMessageHandler.ts#L247-L257
- A returning client gives its last version number and gets each later version, or a message that nothing changed. https://github.com/ether/etherpad/blob/624dc87ebd31/src/node/handler/PadMessageHandler.ts#L1417-L1479
- The browser keeps sent and not yet sent edits apart, and adjusts both when somebody else's edit arrives. https://github.com/ether/etherpad/blob/624dc87ebd31/src/static/js/changesettracker.ts#L108-L122
- After a reconnect, the browser first applies the missed versions and then sends its own waiting edits. https://github.com/ether/etherpad/blob/624dc87ebd31/src/static/js/collab_client.ts#L499-L509

**What the authors wrote** (the part after the quote is our reading):
- 2020-05-29 (commit): "Don't allow edits during reconnecting" The author calls it "not the best fix". We read it as choosing a locked editor over edits that might get lost. https://github.com/ether/etherpad/commit/b2a723e57fc4
- 2026-04-07 (commit): "Any revisions appended during that await window are broadcast to existing room members but the connecting socket misses them." Text and version number were read at different moments, and new edits could fall between loading and joining. Both gaps were closed in this change. https://github.com/ether/etherpad/commit/31e0a6112611
- 2026-04-16 (commit): "any edits made while disconnected were not sent to the server until the user made another change" Reconnecting is not finished when the socket is open. The waiting edits must be sent without help from the user. https://github.com/ether/etherpad/commit/3ef99bb03a63
- 2026-07-27 (commit): "The gate and the write now refer to the same" The right to write was checked for one document, but the target was read again later from the connection, which could have changed. A waiting edit could then reach a read-only document. Keep the checked document with the edit. https://github.com/ether/etherpad/commit/4d95a12845d4
- 2026-11-16 (commit): "so a retried non-canonical edit no longer string-matched its stored revision and was applied twice" Another fix in the same change altered how edits are stored, which broke the comparison for repeats. This shows the weak side of comparing content instead of using an id. https://github.com/ether/etherpad/commit/263e4a5b5977

## nextcloud/text
Text editor app of the Nextcloud file platform, written in TypeScript and PHP. It uses the Yjs CRDT library. License: AGPL-3.0-or-later.

**Limits of this example:** The server stores and forwards edits but does not merge them, so a client with a missing edit could save an incomplete state. Live editing works through ordinary web requests behind an object that looks like a WebSocket. The Markdown file is written from the text that a client sends. If the file was changed outside the editor, saving stops with a conflict that a person must solve. The editor becomes read-only when the connection problem lasts longer than a set time, five minutes by default.

**Code and documents:**
- Sent edits leave the outbox only if they are still the same data that was sent. A newer edit stays. https://github.com/nextcloud/text/blob/e6961d8e856d/src/services/Outbox.ts#L78-L95
- A client normally gets the edits after its own version. A client that asks for help gets the saved state and also older edits. https://github.com/nextcloud/text/blob/e6961d8e856d/lib/Service/DocumentService.php#L307-L328
- When an edit is missing, the client does not move its version number forward and asks the server for recovery. https://github.com/nextcloud/text/blob/e6961d8e856d/src/services/WebSocketPolyfill.ts#L110-L120
- After opening, the client waits until its local browser copy is loaded. If that copy has unsaved changes, it sends them and saves. https://github.com/nextcloud/text/blob/e6961d8e856d/src/components/CollaborativeEditor.vue#L682-L688
- A save stops with a conflict if the file was changed outside, and an older version does not replace a newer saved one. https://github.com/nextcloud/text/blob/e6961d8e856d/lib/Service/DocumentService.php#L460-L496

**What the authors wrote** (the part after the quote is our reading):
- 2022-10-17 (commit): "that does not need to understand state vectors and so on" The authors kept the server simple on purpose and also reduced traffic. In our view, the later recovery problems are partly the price of this choice. https://github.com/nextcloud/text/commit/eb677149c132
- 2023-12-11 (commit): "Preserve the queue so we can use it once the network is back up." The last attempt to send during a disconnect also fails. Unsent edits must survive that failure. https://github.com/nextcloud/text/commit/fdd77eff65ed
- 2024-09-30 (commit): "From that point on all changes in the second tab will depend on the step that other clients did not receive." Tabs of one browser also shared edits directly. An edit could reach the second tab without reaching the server, so the authors switched this path off. https://github.com/nextcloud/text/commit/527fc318c749
- 2025-09-30 (commit): "This is done to workaround race conditions where the state with the missing step got persisted in the document state." A saved state could itself lack an edit. The server now also sends the 200 edits before the last save. The authors call this a workaround. https://github.com/nextcloud/text/commit/87098ae99f86
- 2026-11-18 (commit): "The server stored them twice, so the save only covered the first copy." Two parts of the client sent the same edits after a reconnect. Now only one sending runs at a time. https://github.com/nextcloud/text/commit/1a73296a59be
- 2026-11-25 (commit): "Each write blocked the other one, and Text answered both requests as if nothing needed saving" Two saves at once could both fail without an error message, so the file kept its old content. Saves of one document now run one after another. https://github.com/nextcloud/text/commit/c541c7b777dc

## excalidraw/excalidraw
Open-source whiteboard for drawing together, written in TypeScript. It merges whole shapes, not single letters. License: MIT.

**Limits of this example:** The unit of merging is one shape. If two people change the same shape or the same text box at once, the higher version wins and the other edit is dropped. Deletion markers are sent for one day only. We infer that a client that was away longer could bring a deleted shape back. The stored drawing is encrypted, and the merge runs in the browser of the person who saves. Saves are grouped, up to 20 seconds apart, so other people or the open tab hold the newest changes until then.

**Code and documents:**
- The higher version of a shape wins. For equal versions, a random number stored with the shape decides, so every client chooses the same one. A shape that is being created or resized stays local. https://github.com/excalidraw/excalidraw/blob/c2afe49b0c37/packages/excalidraw/data/reconcile.ts#L23-L46
- Shapes that only one side has are kept. The result is sorted by an order value stored in each shape. https://github.com/excalidraw/excalidraw/blob/c2afe49b0c37/packages/excalidraw/data/reconcile.ts#L84-L119
- A save reads the stored drawing, merges it with the local one and writes the result in one database transaction. https://github.com/excalidraw/excalidraw/blob/c2afe49b0c37/excalidraw-app/data/firebase.ts#L209-L241
- The client merges the stored drawing into its own copy and then queues a save, because its own changes made while disconnected are not stored yet. https://github.com/excalidraw/excalidraw/blob/c2afe49b0c37/excalidraw-app/collab/Collab.tsx#L1010-L1039
- Deleted shapes are still shared for a limited time, so that other clients learn about the deletion. https://github.com/excalidraw/excalidraw/blob/c2afe49b0c37/excalidraw-app/data/syncable.ts#L13-L23

**What the authors wrote** (the part after the quote is our reading):
- 2020-03-15 (pull request, merged): "we can use the same reconciliation algorithm for every type of modification" A deletion became a normal change with a marker on the shape, instead of a separate list. The author says this made the code simpler. https://github.com/excalidraw/excalidraw/pull/952
- 2020-05-07 (pull request, merged): "we need to assume that messages may be dropped, so we periodically sync all elements" Sending only changed shapes saves traffic, but one lost message would leave copies different. The regular full send repairs this. https://github.com/excalidraw/excalidraw/pull/1554
- 2022-04-17 (pull request, merged): "we no longer overwrite remote (firestore) data with ours, but instead reconcile both states" A higher total version did not prove that a client had everything. The save now merges first. https://github.com/excalidraw/excalidraw/pull/4991
- 2026-01-04 (pull request, merged): "reverting local changes made during the saving process" The merged result came back after the user had already continued to draw. The answer to a save must also be merged, not simply put on the screen. https://github.com/excalidraw/excalidraw/pull/10597

## Lessons
- Choose the unit of merging on purpose. Whole shapes are simple and work for a whiteboard (Excalidraw); long text needs merging by letters or words (Etherpad, Nextcloud Text).
- Test the reconnect more than the normal case. Etherpad and Nextcloud Text both fixed waiting edits that were kept back, lost or sent twice.
- Give each edit its own id. Comparing content works until the stored form changes (Etherpad).
- Never save a state that is known to be incomplete. It spreads the gap to everybody who opens the document later (Nextcloud Text).
- Merge when saving, and merge again when the saved result returns (Excalidraw).
- Use one path for edits. A second path between tabs left other people with a gap (Nextcloud Text).

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/edit-one-document-together/
