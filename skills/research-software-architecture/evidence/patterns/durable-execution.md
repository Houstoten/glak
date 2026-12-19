# Durable Execution

Execute long-running multi-step processes as journaled workflows that resume from the last checkpoint after any crash, redeploy, or outage without redoing completed work.

Also called: Durable Workflow, Crash-Proof Execution, Persistent Workflow, Workflow-as-Code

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
