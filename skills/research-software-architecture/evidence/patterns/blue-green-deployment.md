# Blue-Green Deployment

Eliminate deployment downtime by maintaining two identical production environments and switching traffic atomically between them, enabling instant rollback to the previous version.

Also called: Blue/Green Release, Red/Black Deployment, Dual-Environment Deployment

## Problem
Deploying new application versions to production requires taking the existing system offline or performing risky in-place upgrades.

## How it works
Maintain two identical, independently deployable production environments designated blue (current live) and green (standby). Deploy the new version exclusively to the idle green environment and run comprehensive validation against it while blue continues serving all production traffic undisturbed. Once validated, atomically switch the traffic routing layer so all requests flow to green. The former blue environment remains intact as an instant rollback target. If the green environment exhibits problems post-switch, revert traffic back to blue in seconds.

## Fits when
- Zero-downtime deployment is a hard requirement dictated by SLA or SLO mandates
- Instant rollback capability is needed for production releases
- Running containerized or cloud-native workloads with Infrastructure as Code automation
- Stateless or externally sessionable applications where session affinity is not required

## Leave it out when
- Budget-constrained environments that cannot absorb double infrastructure cost
- Heavily stateful applications with no external session store or session migration strategy
- Extremely large infrastructure footprint where full duplication is impractical
- Simple internal tools where brief maintenance-window downtime is acceptable

## Costs
- Double infrastructure cost while both environments run simultaneously during the transition window
- Database schema migrations must remain backward-compatible or use expand-contract pattern
- Stateful applications need shared session stores or session draining during the switch
- Newly activated environment may experience cold-cache performance degradation until warmed up

## Instead of it
- [Canary Deployment](canary-deployment.md): Take that when a problem shows only under real traffic and a small share of users may meet it first.
- [Rolling Deployment](rolling-deployment.md): Take that when running two full copies costs too much and a slower way back is fine.

## Needs
- [Health Check](health-check.md): The switch is only safe if ready really means ready.

## Often used together in the pages
[Reconciliation Loop](reconciliation-loop.md), [Distributed Lock](distributed-lock.md), [CI/CD Pipeline](ci-cd-pipeline.md), [GitOps](gitops.md), [Infrastructure as Code](infrastructure-as-code.md), [Least Privilege](least-privilege.md)
