# Durable Execution

Execute long-running multi-step processes as journaled workflows that resume from the last checkpoint after any crash, redeploy, or outage without redoing completed work.

Also called: Durable Workflow, Crash-Proof Execution, Persistent Workflow, Workflow-as-Code

## Seen in these pages
- [Delete everything about a user or customer, in every store, and be able to show it](../delete-a-users-data-completely.md): Runs the steps as one saved workflow that continues after a crash. It can replace your own progress table.
- [Know when an item that passes through several services is finished](../know-when-an-item-is-finished-across-services.md): A workflow engine starts the steps and waits for them. See long-running-workflow-that-survives-crashes.
- [Run a long workflow that survives crashes](../long-running-workflow-that-survives-crashes.md): Saves every step result and rebuilds the workflow's position from saved data after a crash. Use an existing engine for this, such as Temporal, which began as a fork of Cadence. For a short fixed list of steps, a status column and a job are enough.
- [Split data across servers and move it safely](../shard-and-rebalance.md): Saves each step of a move, so a new coordinator continues or cancels it after a crash.
- [Generate and deliver scheduled reports written by an LLM](../write-scheduled-reports-with-an-llm.md): Runs the few coarse stages, each with its own timeout and retry rule. A plain job with a saved state per stage also works.

## Problem
Long-running multi-step processes — order fulfillment over hours, customer onboarding over months, multi-call LLM agent runs, document pipelines, human-approval workflows — must survive worker crashes, machine reboots, rolling deploys, and upstream API outages without losing context or re-executing side effects.

## How it works
Express business logic as a workflow function whose runtime journals every external interaction — activity invocations, timers, signals received, child workflows started — to a persistent event history. Each step's input and result is checkpointed before control returns to the workflow. On crash or restart, any worker can pick up the workflow, replay the event history from the beginning, and use the recorded results in place of re-executing completed steps; execution then continues from the first un-journaled command.

## Fits when
- Business processes that span minutes to months and must survive worker restarts
- AI agent runs and multi-call LLM pipelines that include tool use, retries, and human approval
- Sagas across services where compensation must execute reliably even after coordinator crashes
- Workflows with explicit human-in-the-loop pauses for approvals, escalations, or manual review

## Leave it out when
- Stateless request/response work that completes within a single request and never needs to resume
- Latency-critical hot paths where per-step journaling overhead is unacceptable
- Pure fan-out workloads better served by a queue and idempotent consumers with no multi-step orchestration
- Throwaway scripts where the operational cost of running a workflow engine outweighs the resilience benefit

## Costs
- Workflow code must be deterministic; wall-clock reads, random numbers, network calls, and many library calls are forbidden inside workflow context
- Non-determinism bugs are subtle — changing the order of awaited activities in a deployed workflow can crash all in-flight instances on next replay
- Activities execute at-least-once, so every side-effecting step must be idempotent or guarded with an idempotency key
- Introduces an infrastructure dependency — dedicated cluster, sidecar, managed runtime, or schema in the application database

## Instead of it
- [Event-Driven Architecture](event-driven-architecture.md): Decouple system components by routing all inter-service communication through asynchronous events, enabling independent scaling, fault isolation, and real-time responsiveness.
- [Reconciliation Loop](reconciliation-loop.md): Keep a system in its declared state by repeatedly comparing what is wanted with what exists and taking the next small step to close the difference.
- [Leader Election](leader-election.md): Let equal instances agree on one that performs a coordinating role for a limited term, and replace it automatically when it fails.
- [Checkpointing](checkpointing.md): Save how far a long scan, stream or computation has got, so that a restart continues from there and neither skips nor double-counts work.
- [Choreography](choreography.md): Run a process across several services without a central coordinator: each service reacts to events, does its own step, and publishes what happened.
- [Scheduled Jobs](scheduled-jobs.md): Start work at planned times, record each planned run as its own durable item, and state what happens when a run is missed, repeated or still going.

## Needs
- [Idempotent Operations](idempotent-operations.md): Ensure an operation produces the same result regardless of how many times it executes, enabling safe retries and duplicate message handling in distributed systems.

## Often used together in the pages
[Reconciliation](reconciliation.md), [Idempotent Operations](idempotent-operations.md), [Retry](retry.md), [Outbox Pattern](outbox.md), [Timeout](timeout.md), [Checkpointing](checkpointing.md)
