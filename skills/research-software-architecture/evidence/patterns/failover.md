# Failover

Move a role that only one node may hold to a prepared standby when that node fails, without two nodes holding it at the same time.

Also called: Active-Passive, Primary-Standby Switch, Automatic Promotion, High Availability Pair

## Seen in these pages
- [Connect an application to a language model and keep the model replaceable](../connect-an-app-to-language-models.md): Moves to a second model that has passed the same tests.

## Problem
The primary database stops at night, and writes fail until somebody wakes up and promotes the replica by hand. A script that promotes the replica when it cannot reach the primary seems to solve this. Then the network between the two breaks for less than a minute.

## How it works
Keep a standby that copies the primary continuously. Treat failover as five separate steps. Detect: ask from several places, and wait long enough that a short pause is not a failure. Decide: let one component that needs a majority of votes, such as etcd or an odd number of sentinels, give the role to one node for a limited time. Fence: make sure that the old primary can no longer write before the new one starts. It stops by itself before its time runs out, a watchdog resets the machine if the software hangs, or its power, disk or network is cut from outside.

## Fits when
- One node holds a role that cannot be shared, such as a writable database, a scheduler or a fixed IP address
- The accepted outage is shorter than the time a person needs to react or to restore a backup

## Leave it out when
- All instances can serve every request; use load-balancing and let the others take over
- Only two nodes exist and nothing else can vote or cut one off; promote by hand after checking that the old one is off
- The data store already replaces its leader through a quorum; configure and test that, and do not add a second mechanism
- Bad data or a faulty deployment is the cause; the standby has copied it, so restore a backup or roll back

## Costs
- A standby has to be paid for, watched and tested, because a broken standby is noticed only when it is needed
- Asynchronous copies lose the last writes, and the business has to accept that in advance

## Instead of it
- [Graceful Degradation](graceful-degradation.md): The product is still useful without the failed part.
- [Model Cascade Routing](model-cascade-routing.md): Send each request to the cheapest model that can handle it; escalate to a stronger model only when a router or post-hoc verifier judges the cheap-model output insufficient.
- [Quorum](quorum.md): Accept an operation only when enough replicas confirm it that any two such groups share a member, so the system works through failures without losing or contradicting decisions.

## Often used together in the pages
[Agent Evaluation](agent-evaluation.md), [Guardrails](guardrails.md), [LLM as Judge](llm-as-judge.md), [Model Gateway (LLM Gateway)](model-gateway.md), [Prompt Versioning](prompt-versioning.md), [Self-Correction Loop](self-correction-loop.md)
