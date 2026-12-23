# Operational Transformation

Let several people edit one document at once by adjusting each change to the changes accepted before it, in an order that a server decides.

Also called: OT, Operation Rebasing, Collaborative Editing With a Central Order

## Seen in these pages
- [Let several people edit the same document at the same time](../edit-one-document-together.md): The other way to merge. The server puts edits in one order, and each new edit is adjusted to the edits that came before it. Choose this or a CRDT, not both.

## Problem
Two people type in the same document. Anna inserts a word at the start while Ben deletes the character at position 20. Ben's change arrives with the number 20, but the text has moved, so another character is deleted. Each browser applied its own change first, and the two screens now show different texts.

## How it works
Describe each edit as an operation with positions, for example keep 5, insert "abc", delete 2. Send it together with the version of the document it was made on. The server puts all operations in one order. If others were accepted after that version, it transforms the new one against each of them, applies it, saves it with the next number and sends it to everyone. A client shows its own edits at once. It keeps one sent operation that is not yet confirmed, and a list of later ones.

## Fits when
- Several people edit the same text, rich text or tree at the same time, and a server is part of the system anyway
- The server has to check, refuse or record every change

## Leave it out when
- Copies must merge without a server, or after weeks offline; use a crdt
- People edit different fields of a form; send single fields with a version, or let the last write to each field win
- One person edits at a time; use optimistic-concurrency-control or a lock with a visible owner
- An editor library brings its own protocol, such as the collab modules of ProseMirror and CodeMirror; use that

## Costs
- One place must order all changes to a document, so editing with others stops when it is unreachable
- Mistakes in transform appear only for rare combinations and silently make copies differ

## Instead of it
- [Conflict-Free Replicated Data Type](crdt.md): Store data in a form whose copies can be changed separately and merged in any order, so that all copies become equal without a central server deciding.
- [Pessimistic Locking](pessimistic-locking.md): Lock data before reading it for a change, so that competing transactions wait or fail at once instead of overwriting each other or redoing finished work.
- [Optimistic Concurrency Control](optimistic-concurrency-control.md): Detect conflicting concurrent modifications at commit time by comparing version markers rather than holding locks, enabling lock-free read access and retrying only when stale writes are discovered.

## Often used together in the pages
[Offline-First Architecture](offline-first.md), [Atomic Read-Modify-Write](atomic-read-modify-write.md), [Conflict-Free Replicated Data Type](crdt.md), [Soft Delete](soft-delete.md), [Optimistic UI Updates](optimistic-ui-updates.md), [Idempotent Operations](idempotent-operations.md)
