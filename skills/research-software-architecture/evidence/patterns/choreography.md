# Choreography

Run a process across several services without a central coordinator: each service reacts to events, does its own step, and publishes what happened.

Also called: Event Choreography, Choreography-Based Saga, Decentralized Workflow

## Seen in these pages
- [Take a payment or order and reliably tell other services](../pay-and-notify.md): Shipping, email and accounting react to the stored payment event, and the payment code does not call them.

## Problem
A checkout service calls payment, stock, shipping and mail one after another. Each new step means changing and deploying checkout, and when mail is down, orders fail. The team replaces the calls with events, and a new failure appears. An order is paid but never shipped, and nobody notices for days, because no service knows that a step is missing.

## How it works
Each service subscribes to the events it cares about, changes only its own data, and publishes a fact in the past tense, such as PaymentCaptured. The sender does not name the receiver. In one database transaction the handler records the event id, applies the change and stores the next event for publishing; this makes repeated delivery harmless and prevents a change without its event. A step that needs two facts keeps a small row for each order, marks what has arrived in any order, and starts when all is there. Failures are events too, and each service undoes its own work when it sees one.

## Fits when
- The process has few steps, and most of them are independent reactions to one fact
- The services belong to different teams that should deploy without asking each other
- Work after the main result, such as search indexing, mail or statistics

## Leave it out when
- The process has many steps in a fixed order, branches or human decisions; use a coordinator such as durable-execution
- Somebody must ask at any time where a process stands and stop or repeat a step; a coordinator stores this state
- All steps are in one service and one database; use a transaction and function calls
- The caller needs the result in the same request; call the service directly

## Costs
- The process can only be seen by combining events, so tracing and a process view are necessary
- Timeouts, retries and undo steps are written again in each service
- A changed event can break listeners that the publishing team does not know

## Instead of it
- [Durable Execution](durable-execution.md): Take one stored workflow when the process has many steps, deadlines or undo steps and one team owns it.

## Needs
- [Idempotent Operations](idempotent-operations.md): Event delivery can repeat, so each reaction must be safe to run twice.

## Often used together in the pages
[Timeout](timeout.md), [Reconciliation](reconciliation.md), [Finite State Machine](finite-state-machine.md), [Dead Letter Queue](dead-letter-queue.md), [Idempotent Operations](idempotent-operations.md), [Outbox Pattern](outbox.md)
