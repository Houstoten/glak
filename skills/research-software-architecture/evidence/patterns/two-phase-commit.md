# Two-Phase Commit

Make one transaction commit in several databases or shards, or in none, by asking each to promise first and then recording one durable decision.

Also called: 2PC, Atomic Commitment, XA Transaction, Distributed Transaction

## In a real project: citusdata/citus
Citus, an extension that spreads PostgreSQL tables over several servers.

- What it does: For a write on several servers, the coordinator first asks every worker to prepare. A record saved together with its own commit is the decision, and a recovery job finishes or cancels what a crash left open.
- Limits: It works because every participant is PostgreSQL and supports prepared transactions. An HTTP API or a payment provider cannot take part.
- Before the local commit, all remote transactions are prepared and checked for failures. https://github.com/citusdata/citus/blob/bcb8b96c0335/src/backend/distributed/transaction/transaction_management.c#L559-L569
- The saved record means "commit". Recovery uses it to decide about transactions that are still prepared. https://github.com/citusdata/citus/blob/bcb8b96c0335/src/backend/distributed/transaction/transaction_recovery.c#L87-L89
- 2026-03-26 (pull request, merged): "This eliminates the overhead of BEGIN → PREPARE TRANSACTION → COMMIT PREPARED for the common case of single-statement, single-shard procedures." The extra steps cost time even when only one server is written. The authors added a setting, off by default, that skips them for that case. https://github.com/citusdata/citus/pull/8524

## Problem
A change touches two databases or two shards. Each can commit on its own, but a crash between the two commits leaves one changed and the other not. Reversing the order only changes which half is missing. Undoing the first commit later is not the same as atomicity, because others may already have acted on it.

## How it works
A coordinator gives the transaction a unique id. In phase one each participant does its work, checks all its rules, stores the result durably and answers "prepared". From then on it must be able to commit even after a crash, and it may not decide alone. If all have prepared, the coordinator durably records "commit". That record is the moment of commitment. Any refusal or timeout before it means abort. In phase two the coordinator sends the decision to all participants, repeating it until each has confirmed. A participant that prepared and heard nothing keeps its locks and asks for the decision.

## Fits when
- Moving or changing data across shards of a database that you operate, in one region and within milliseconds
- A database, transaction manager or stream processor already provides the protocol and its recovery
- An intermediate state is not acceptable and cannot be compensated

## Leave it out when
- The data can live in one database or shard; use one local transaction
- The other side is a message broker or search index; use outbox
- The steps cross services, companies or people, or take seconds; use saga
- A participant cannot prepare, as with most HTTP APIs; use idempotent-operations with retries

## Costs
- A coordinator failure can block rows until it returns
- Several more round trips and durable writes than a local commit, with locks held meanwhile
- Readers can still see one participant committed before the other, unless reads are coordinated too
- Operators must watch for forgotten prepared transactions and know how to resolve them

## Instead of it
- [Eventual Consistency](eventual-consistency.md): A short delay between the copies is acceptable.
- [Idempotent Operations](idempotent-operations.md): When one of the two systems cannot prepare, save locally first and repeat the other call safely until it succeeds.
- [Saga](saga.md): Coordinate distributed transactions across multiple services using a sequence of local transactions with compensating actions to maintain data consistency without two-phase commit.
- [Outbox Pattern](outbox.md): Guarantee atomic publication of domain events by writing outbound messages to a database outbox table within the same transaction as business data.

## Needs
- [Write-Ahead Log](write-ahead-log.md): Make a description of each change durable in an append-only log before changing the main data, so a crash can be repaired by replaying the log.
- [Idempotent Operations](idempotent-operations.md): Ensure an operation produces the same result regardless of how many times it executes, enabling safe retries and duplicate message handling in distributed systems.
