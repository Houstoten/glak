# Reconciliation Loop

Keep a system in its declared state by repeatedly comparing what is wanted with what exists and taking the next small step to close the difference.

Also called: Control Loop, Controller Pattern, Desired State Reconciliation, Level-Triggered Control

## Problem
Software often manages things it does not fully control: cloud resources, DNS records, subscriptions at a payment provider, copies of data. Code that reacts to each event with a fixed action works until an event is lost, a process dies between two steps, or someone changes the resource by hand.

## How it works
Store the desired state as data. A controller takes the key of one object, reads its desired state and its actual state now, compares them, and makes the changes that are missing. Then it records what it observed. An event only says "look at this object"; it does not say what to do. A full pass at intervals finds lost events and outside changes. If a step fails, the key goes back into the queue with a growing delay, and the next run starts again from observation. So startup, retry, repair and normal operation all use the same code.

## Fits when
- Managing resources behind an API that can fail, be slow or be changed by others
- Keeping two systems in agreement when events between them can be lost
- Work whose goal can be written as a state, for example "three replicas" or "this domain points here"

## Leave it out when
- The actual state cannot be read back, for example an e-mail that was sent; use outbox and idempotent-operations
- The order and history of steps matter, as in an approval process; use durable-execution or saga
- Both states are in one database; a transaction or a constraint keeps them equal

## Costs
- The result arrives later, so callers need a status to watch
- The current state does not show how it came about, unless changes are logged
- A defect in comparison can loop for ever, and a defect in reading can delete healthy resources at scale
- The full pass puts steady load on external APIs and their rate limits
