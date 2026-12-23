# Quorum

Accept an operation only when enough replicas confirm it that any two such groups share a member, so the system works through failures without losing or contradicting decisions.

Also called: Majority Quorum, Read/Write Quorum, Quorum Consensus

## Seen in these pages
- [Elect one leader among several servers](../elect-one-leader.md): Works inside the consistent store that the page asks for, such as etcd. Two sides of a network split cannot both get a majority, so they cannot both record a leader.

## Problem
Data is kept on several machines so that one can fail. Waiting for all of them stops the system when one is down. Waiting for one risks losing the write with that machine, and a reader that asks another copy does not see it. When the network splits, both sides may continue and make different decisions.

## How it works
Fix the set of N voting replicas and require confirmation from a group large enough to overlap with every other group that matters. For decisions such as electing a leader or committing a log entry, use a majority, floor(N/2) + 1. Two majorities always share a replica, so two sides of a split cannot both decide. For separate reads and writes, choose R and W with R + W > N, so each read asks at least one replica that has the last confirmed write. Also choose W > N/2, so two writes cannot both succeed on separate replicas.

## Fits when
- Choosing cluster size, zone placement or read and write levels of etcd, ZooKeeper, Cassandra or a similar system
- Metadata, locks, leader records or money must survive machine loss without two versions of the truth

## Leave it out when
- One database with a standby and a tested failover meets the recovery goals
- Old or conflicting values are acceptable; use eventual-consistency and one confirmation
- Only read capacity is missing; use read-replica
- You would write the consensus code yourself; use an existing store or a tested Raft library

## Costs
- Losing a majority stops writes, and repairing that by hand can lose data
- Every confirmed write pays at least one network round trip

## Instead of it
- [Failover](failover.md): Take one primary with a standby when a short stop or the loss of the last writes is acceptable and you have only two servers.
- [Conflict-Free Replicated Data Type](crdt.md): Store data in a form whose copies can be changed separately and merged in any order, so that all copies become equal without a central server deciding.
- [Eventual Consistency](eventual-consistency.md): Allow temporary data divergence across distributed replicas in exchange for higher availability, lower latency, and partition tolerance, guaranteeing convergence given sufficient time.

## Often used together in the pages
[Fencing Token](fencing-token.md), [Heartbeat and Lease](heartbeat-lease.md), [Leader Election](leader-election.md), [Timeout](timeout.md), [Optimistic Concurrency Control](optimistic-concurrency-control.md), [Graceful Shutdown](graceful-shutdown.md)
