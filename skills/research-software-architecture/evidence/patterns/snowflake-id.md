# Snowflake ID

Let many machines create unique 64-bit ids without asking each other, with the creation time in the high bits so that ids sort roughly by age.

Also called: Time-Sortable 64-bit ID, Distributed ID Generator, k-Sorted ID

## Seen in these pages
- [Choose ids for records](../choose-record-ids.md): Explains how to build 64-bit ids from time, machine number and counter, and how to keep them unique.
- [Let clients page through a large, changing list](../paginate-large-lists.md): Use unique ids that sort by creation time, so that a single column is both the sort key and the tiebreaker.

## Problem
A database sequence gives short, ordered ids, but every id needs that one database. This is a problem when rows are created on many shards or must have an id before they are stored. Random UUIDs need no coordination, but they are twice as large, have no time order and scatter inserts across the index. A plain timestamp is ordered but not unique.

## How it works
Build a positive 64-bit integer from three parts, highest bits first: milliseconds since a fixed epoch, a worker number and a counter. A common split is 41, 10 and 12 bits, which gives about 69 years, 1024 workers and 4096 ids per millisecond per worker. Uniqueness rests on two rules. No two running generators may have the same worker number, and no generator may use a (time, counter) pair twice, even after a clock correction or restart.

## Fits when
- Several writers or shards need compact, unique ids, and time order is useful
- The id must be known before the insert, for example for related rows or events

## Leave it out when
- One primary database creates all rows; a bigint identity column is simpler
- 128 bits are acceptable; UUIDv7 also sorts by time and needs no worker numbers
- Strict or gapless order is needed, as for invoice numbers or a change feed; use a counter row updated in the same transaction, because database sequences also leave gaps and are not in commit order
- The id must be hard to guess or must hide its age; use a random token for that purpose

## Costs
- Worker numbers must be assigned and reclaimed, which brings back a little coordination
- A clock that is set far back stops id creation
- JavaScript numbers cannot hold the full range, so APIs must send strings
- The epoch and bit split can hardly be changed once ids are stored

## Instead of it
- [Content-Addressable Storage](content-addressable-storage.md): Name each stored blob by a cryptographic hash of its bytes, so that a name always means the same content, equal content is stored once, and every reader can check it.

## Often used together in the pages
[Composite Index](composite-index.md), [Cursor-Based Pagination](cursor-based-pagination.md), [Expand-Contract Migration](expand-contract-migration.md), [Attribute-Based Access Control (ABAC)](attribute-based-access-control.md), [Role-Based Access Control (RBAC)](rbac.md), [Read Replica](read-replica.md)
