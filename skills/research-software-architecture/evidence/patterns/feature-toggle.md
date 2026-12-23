# Feature Toggle

Decouple feature release from code deployment by wrapping functionality behind runtime-configurable conditional checks, enabling gradual rollout, instant kill-switch, and A/B experimentation.

Also called: Feature Flag, Feature Switch, Feature Flipper, Feature Bit

## Seen in these pages
- [Change a public API without breaking the programs that use it](../change-a-public-api-without-breaking-clients.md): Turns the old form off by default but lets an operator turn it on again for a limited time.
- [Replace a legacy module without a big-bang switch](../replace-a-legacy-module-gradually.md): Choose per slice, at run time, whether the new path runs and whether its result is used. These are two separate switches.
- [Roll out features gradually](../roll-out-features-gradually.md): Chooses the old or new code path at run time, from a named flag that has an owner and a removal date.
- [Generate and deliver scheduled reports written by an LLM](../write-scheduled-reports-with-an-llm.md): Switches between the old and new version for a short time.
- [Change a live database schema without stopping the application](../zero-downtime-schema-change.md): Change read and write stages by configuration instead of by deploy, with separate settings for each.

## Problem
Teams practicing continuous delivery must merge code to trunk frequently, yet features often span multiple commits and are not ready for end users. Without a mechanism to hide work-in-progress, teams face a choice between infrequent large releases with high deployment risk or exposing incomplete functionality that confuses users.

## How it works
Wrap new or experimental functionality behind conditional checks called toggle points that consult a toggle router to decide which code path executes. The toggle router reads flag state from an externalized configuration source such as a config file, database, or distributed configuration service.

## Fits when
- Trunk-based development with continuous delivery where features span multiple commits
- Gradual or canary rollout of new functionality to a subset of users
- A/B testing and experimentation requiring per-user routing to feature variants
- Operational resilience requiring instant feature degradation without redeployment

## Leave it out when
- Features small enough to ship in a single atomic commit that need no gating
- Permanent architectural variations where the Strategy pattern is more appropriate
- Teams lacking discipline to remove toggles after their purpose is served
- Systems where toggle evaluation latency is unacceptable on the critical path

## Costs
- Increases code complexity with conditional paths at every toggle point
- Creates testing burden requiring validation of all toggle state combinations
- Stale toggles that are never removed become permanent technical debt
- Misconfiguration of toggle state can cause unexpected behavior in production

## Instead of it
- [Branch by Abstraction](branch-by-abstraction.md): You replace a component step by step.
- [Deterministic Bucketing](deterministic-bucketing.md): A stable percentage of users must see the change.

## Often used together in the pages
[Expand-Contract Migration](expand-contract-migration.md), [Reconciliation](reconciliation.md), [Branch by Abstraction](branch-by-abstraction.md), [Architecture Fitness Function](architecture-fitness-function.md), [Canary Deployment](canary-deployment.md), [Metrics Collection](metrics-collection.md)
