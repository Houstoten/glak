# Conflict-Free Replicated Data Type

Store data in a form whose copies can be changed separately and merged in any order, so that all copies become equal without a central server deciding.

Also called: CRDT, Convergent Replicated Data Type, Commutative Replicated Data Type, Mergeable Data Type

## Seen in these pages
- [Let several people edit the same document at the same time](../edit-one-document-together.md): Merges edits made at the same time, in any order, into the same result on every device. If one server orders all edits, operational-transformation is an equal substitute.
- [Keep an application usable without a connection and send the changes later](../work-offline-and-sync-later.md): Merges changes from many devices with a data type made for it. Consider it for text that people edit together, not for ordinary records.

## Problem
Two people edit the same list offline. When both are online again, the later save replaces the whole list, and the first person's items are gone. Merging the two lists by hand brings back items that were deleted, because a list without an item does not say whether the item was removed or was never seen.

## How it works
Choose a data type with a merge rule that gives the same result for any order and any grouping, and when an update arrives twice. In the state-based form, copies exchange their state and merge it. In the operation-based form they exchange operations; these must reach every copy, and most designs also need them once and in causal order. Pick the type by its conflict rule. A counter keeps one total per replica (two if it can also go down) and takes the larger value for each. A last-writer-wins register keeps the value with the highest (counter, replica id) pair and drops the other.

## Fits when
- Several devices or regions must accept writes to the same data while they cannot reach each other
- Peers synchronize directly or through servers that do not understand the content, as with encrypted documents
- Conflicts have a natural rule, such as counters, sets of tags, presence, notes and shared text

## Leave it out when
- Something must never be exceeded or used twice, such as stock, money or a seat; decide it in one place with a transaction
- One server sees every change and is always needed; give each change a version there, or let the last write to each field win
- Conflicts are rare and a person should decide; use optimistic-concurrency-control and show both versions
- Deleted content must provably disappear from all copies, while devices can be offline without limit

## Costs
- Metadata takes memory and traffic, and removing it safely needs knowledge of what all copies have seen
- The data has to be modelled with the available types; later changes to a type must still merge with old copies

## Instead of it
- [Operational Transformation](operational-transformation.md): Let several people edit one document at once by adjusting each change to the changes accepted before it, in an order that a server decides.
- [Optimistic Concurrency Control](optimistic-concurrency-control.md): Detect conflicting concurrent modifications at commit time by comparing version markers rather than holding locks, enabling lock-free read access and retrying only when stale writes are discovered.
- [Quorum](quorum.md): Accept an operation only when enough replicas confirm it that any two such groups share a member, so the system works through failures without losing or contradicting decisions.

## Often used together in the pages
[Offline-First Architecture](offline-first.md), [Soft Delete](soft-delete.md), [Optimistic UI Updates](optimistic-ui-updates.md), [Idempotent Operations](idempotent-operations.md), [Atomic Read-Modify-Write](atomic-read-modify-write.md), [Operational Transformation](operational-transformation.md)
