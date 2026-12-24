# Optimistic Concurrency Control

Detect conflicting concurrent modifications at commit time by comparing version markers rather than holding locks, enabling lock-free read access and retrying only when stale writes are discovered.

Also called: Optimistic Locking, Optimistic Offline Lock, Version-Based Concurrency, OCC

## Seen in these pages
- [Elect one leader among several servers](../elect-one-leader.md): Makes taking and renewing the lock a conditional write, so only one of several racing candidates succeeds.
- [Take in a stream of events and count each one once, even after crashes and resends](../ingest-events-without-double-counting.md): Accepts new output only if the stored position equals the position where that worker started. This stops an old or duplicate worker. Treat it as required if repeats are not also removed by event id.
- [Keep a copy of your data in another team's or company's system up to date](../keep-a-copy-in-another-system-up-to-date.md): The receiver refuses a version lower than the one it has.
- [Keep players in sync in a multiplayer game](../keep-players-in-sync.md): For turn-based play, refuses a move that was made on an older turn.
- [Keep a search index in step with the database without losing or reversing changes](../keep-search-in-sync-with-the-database.md): Gives each document the row's version. The index rejects a write older than what it already holds.
- [Know when an item that passes through several services is finished](../know-when-an-item-is-finished-across-services.md): Lets one writer close the item. A row lock is an equal substitute.
- [Run a long workflow that survives crashes](../long-running-workflow-that-survives-crashes.md): Saves progress only if the workflow has not changed since it was loaded, so two servers cannot both advance it.
- [Stop two users from booking the same thing or overwriting each other's changes](../prevent-double-booking-and-lost-edits.md): Gives each record a version number. A save with an old number is refused, so a slow editor cannot erase a newer change. No lock is held while somebody types.
- [Read from database replicas without hiding a user's own changes](../read-replicas-without-stale-reads.md): Reject a write if the row has changed since it was read. Reading from the primary does not stop two writers from overwriting each other.
- [Keep a running system matching its declared state](../reconcile-desired-state.md): Refuses a write that is based on an old copy of the object.
- [Replace a pile of conditions or business rules](../replace-a-pile-of-conditions.md): Changes a status only if it still has the expected value, so two requests cannot both make the same step. A list of states in the program does not do this.
- [Run a scheduled job once when several servers are up](../scheduled-jobs-across-servers.md): Moves the next run time forward only if nobody has changed it since it was read. Grafana takes its lock in the same way, with a version number. Needed when a server that was thought dead may come back and still write.
- [Show who changed what, and undo it](../show-who-changed-what-and-undo-it.md): Lets the undo go through only if the record still has the version that the user looked at.
- [Keep an application usable without a connection and send the changes later](../work-offline-and-sync-later.md): Sends the version that the change was based on. The server can then notice that somebody else was faster. Needed when two devices or people can change the same record and a lost text matters.

## Problem
When multiple sessions or processes read and modify the same data concurrently, the default last-writer-wins behavior silently overwrites earlier changes, causing lost updates that go undetected until data corruption surfaces.

## How it works
Attach a version marker to each entity — an integer version number, timestamp, hash, or ETag. When a transaction reads an entity, it captures the current version. Upon committing changes, the system atomically verifies that the stored version still matches the previously read version. If the versions match, the update proceeds and the version increments. If another transaction modified the entity in the interim, the version mismatch raises a concurrency conflict and the committing transaction is rejected. The caller must reload the current state and retry with fresh data.

## Fits when
- Read-heavy workloads with low write contention where most transactions complete without conflict
- Web applications where business transactions span multiple HTTP requests making lock holding impractical
- Distributed systems where acquiring and holding locks across network boundaries is expensive or unreliable
- REST APIs requiring concurrency control via ETag conditional headers

## Leave it out when
- High-contention write scenarios where the same records are frequently modified by many concurrent writers
- Short-lived single-database transactions where row-level locking is cheap and deadlock risk is minimal
- Batch processing operations targeting the same entity set where retry overhead exceeds lock wait cost
- Systems where user experience cannot tolerate late-stage save failures and retry prompts

## Costs
- Wasted work when conflicts occur since all processing since the read must be discarded and repeated
- Degrades under high write contention due to frequent retries increasing latency and resource consumption
- Starvation risk for long-running transactions that repeatedly lose version races to faster concurrent writers
- Requires version columns or timestamps on every concurrency-controlled entity adding storage overhead

## Instead of it
- [Atomic Read-Modify-Write](atomic-read-modify-write.md): The change fits in one statement, such as a counter.
- [Pessimistic Locking](pessimistic-locking.md): Conflicts are common and the work under the lock is short.
- [Distributed Lock](distributed-lock.md): Let one process at a time work on a shared resource across machines, using an expiring lock from a shared store and a fencing token that the resource checks.
- [Fencing Token](fencing-token.md): Number each period of ownership, and have the protected resource refuse requests from an earlier period, so a former owner cannot change data after it was replaced.
- [Leader Election](leader-election.md): Let equal instances agree on one that performs a coordinating role for a limited term, and replace it automatically when it fails.
- [Conflict-Free Replicated Data Type](crdt.md): Store data in a form whose copies can be changed separately and merged in any order, so that all copies become equal without a central server deciding.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Reconciliation](reconciliation.md), [Outbox Pattern](outbox.md), [Retry](retry.md), [Heartbeat and Lease](heartbeat-lease.md), [Leader Election](leader-election.md)
