# Feature Toggle

Decouple feature release from code deployment by wrapping functionality behind runtime-configurable conditional checks, enabling gradual rollout, instant kill-switch, and A/B experimentation.

Also called: Feature Flag, Feature Switch, Feature Flipper, Feature Bit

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
