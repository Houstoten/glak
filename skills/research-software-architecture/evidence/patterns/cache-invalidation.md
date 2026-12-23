# Cache Invalidation

After a committed change, make every cached copy built from the old data unusable, and stop slow cache fills from putting that old data back.

Also called: Cache Purging, Cache Busting, Stale Set Prevention

## Problem
A cache does not know when its source changes. A write path that forgets one derived key leaves a list or a count wrong while the detail page is right. Deleting every key is still not enough. A reader can miss, load the old row and pause; the writer commits and deletes the key; then the reader stores the old row.

## How it works
Commit the change, then purge every key derived from it, and keep a TTL as the backstop for a lost purge. Make storing a fill conditional, so that a purge defeats every fill that started before it. There are three ways. Tombstone: the purge replaces the value with a short-lived marker, and fills may not overwrite it. This is safe only while the marker outlives replica lag plus the longest fill. Generation: a value that changes on each purge is part of the cache key; the reader notes it before reading the source, so a late fill lands under a key that nobody reads.

## Fits when
- An old value that survives a change causes harm or confusion, for example in roles, settings, prices or published content
- Data is read far more often than it changes, and the changes pass through code or a log that you control

## Leave it out when
- The staleness that a short TTL gives is acceptable; use the TTL alone
- The key can contain a content hash or revision that readers already know; a change then simply uses a new key
- A decision must never use old data, such as a payment or a final permission check; read the source

## Costs
- Every new write path and every new cached view must be added to the purge rules
- Readers can still see the old value between commit and purge
