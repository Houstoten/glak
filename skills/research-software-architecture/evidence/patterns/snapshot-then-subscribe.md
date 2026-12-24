# Snapshot Then Subscribe

Join a full read of the current state to a live stream of changes so that no change is lost between them and none is applied twice.

Also called: List-Watch, Initial State Plus Live Updates, Buffered Snapshot

## Seen in these pages
- [Choose how application data reaches a warehouse for reports](../move-app-data-to-a-warehouse.md): Joins the first full copy and the later changes without a gap.
- [Let several people edit the same document at the same time](../edit-one-document-together.md): Joins the loaded document and the live edits without a gap when somebody opens the page.
- [Keep players in sync in a multiplayer game](../keep-players-in-sync.md): Gives a late or returning player one full state and then every change after it, with no gap.
- [Keep a search index in step with the database without losing or reversing changes](../keep-search-in-sync-with-the-database.md): Joins a rebuild with live changes, so that nothing between the two is missed and a live change wins over an older row.
- [Show changes in open browser tabs at once, without gaps after a lost connection](../push-live-updates-to-browsers.md): Starts collecting events before reading the first full state, then applies the collected events to that state.

## Problem
A page loads its data and then opens a live connection. A change saved after the read and published before the subscription started is in neither, so the page stays wrong until the next reload. Opening the connection first is not enough either: events that arrive during the read are applied to nothing, or the slower read then overwrites them.

## How it works
Despite the name, the snapshot must not be read before events are being collected. There are two safe forms. With a buffer: subscribe, wait until the subscription is confirmed, collect events, start the read, then apply the collected events and continue live. With a position: read the state together with the stream position it reflects, and subscribe from exactly that position; this needs a stream that keeps history. The buffer can be in the browser or on the server. Each record and event carries a version, so an event already included in the state changes nothing.

## Fits when
- A screen, cache or worker keeps a copy of state and then follows its changes
- A missed change would stay unnoticed

## Leave it out when
- Events only say that something changed and the client reads again each time; subscribe, then read, and read again if a signal came during the read
- Polling every few seconds is fresh enough; each poll is a full read
- Only new items matter and older state is not shown, as with a notification sound
- The state is too large to load; load one page or one record at a time and follow only what is loaded

## Costs
- Each event type needs code that applies it to loaded state, and that code can differ from the normal read

## Instead of it
- [Cursor-Based Pagination](cursor-based-pagination.md): The client only needs to read a list once.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Outbox Pattern](outbox.md), [Change Data Capture (CDC)](change-data-capture.md), [Checkpointing](checkpointing.md), [Reconciliation](reconciliation.md), [Resumable Event Stream](resumable-event-stream.md)
