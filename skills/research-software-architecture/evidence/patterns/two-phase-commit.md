# Two-Phase Commit

Make one transaction commit in several databases or shards, or in none, by asking each to promise first and then recording one durable decision.

Also called: 2PC, Atomic Commitment, XA Transaction, Distributed Transaction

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
