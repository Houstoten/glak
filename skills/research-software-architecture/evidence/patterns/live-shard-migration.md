# Live Shard Migration

Move one part of the data to another server while it is in use, so that every accepted write arrives and only one server accepts writes at any moment.

Also called: Online Resharding, Shard Handoff, Live Partition Move

## Problem
A part of the data must leave its server because the server is full, busy or being replaced. Copying takes minutes or hours, and users keep writing. A plain copy misses those writes. Changing the route first sends users to missing data.

## How it works
Copy while the old owner serves, then hand over in a strict order. Note the change-log position, copy a snapshot, and apply the changes since that position. When the delay is small, stop writes at the old owner itself, durably. Wait until the writes already in progress have ended. Only now read the last log position, and wait until the new owner has applied it. Then save one decision, commit or abort, in a durable store that keeps the first answer. Before a saved commit, every failure leads to abort and the old owner opens again.

## Fits when
- A part is too large to copy inside an acceptable write pause
- Parts move regularly, for growth or balance

## Leave it out when
- The part can be copied during a short announced write pause; stop writes, copy, switch
- The database moves its own data; use its tool, such as Vitess Reshard, the MongoDB balancer or Redis Cluster slots
- Storage is shared between servers; only ownership has to move, so close at the old owner and open at the new one

## Costs
- Two copies need space, and the busy source does extra work during the move
