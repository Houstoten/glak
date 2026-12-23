# Fencing Token

Number each period of ownership, and have the protected resource refuse requests from an earlier period, so a former owner cannot change data after it was replaced.

Also called: Fencing Epoch, Ownership Epoch, Sequencer, Generation Number

## Problem
A lock, lease or election picks one owner, but it cannot recall requests from the previous one. A process can pause after it checked its lease, or its write can sit in a network queue, and arrive after a new owner has started. The old owner is not faulty and does not know that it was replaced.

## How it works
Take a number from the same atomic step that grants ownership, and make each grant's number higher than all earlier ones for that resource. Send it with every request that has an effect. The resource durably stores the highest number it has accepted, and refuses a lower one in the same atomic step as the write. A new owner first registers its number at the resource, then reads state, then works. Registering first shuts out the old owner before the new one bases a decision on what it read. A refused owner stops; it does not fetch a new number and resend the old work.

## Fits when
- A lock, lease, leader or shard owner writes to something outside the store that granted the role
- An owner keeps state in memory and would overwrite newer data from it
- Commands can be delayed or reordered, for example "open shard" and "close shard" during a move

## Leave it out when
- The lock and the data are in one database transaction; a row lock held until commit already excludes others
- Each write depends only on the version of one record; use optimistic-concurrency-control
- A repeated or late run is harmless, or a key makes it so; use idempotent-operations
- The receiver cannot compare numbers, as with most third-party APIs; use its idempotency key or conditional request

## Costs
- Every write path to the resource needs the check; one path without it removes the protection
- The counter becomes data that must survive failover, restore and cleanup
- Effects that already left the resource, such as a sent e-mail, are not undone
- An owner that stores and serves the data itself is not stopped by a number it has not heard about, and it can still answer reads from old state. Moving such a shard needs a confirmed stop or a lease as well
