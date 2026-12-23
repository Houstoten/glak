# Blue-Green Deployment

Eliminate deployment downtime by maintaining two identical production environments and switching traffic atomically between them, enabling instant rollback to the previous version.

Also called: Blue/Green Release, Red/Black Deployment, Dual-Environment Deployment

## Seen in these pages
- [Organize infrastructure code for several environments](../organize-infrastructure-code.md): Builds the replacement of a risky resource next to the old one, moves the traffic and any stored data, and deletes the old one in a later change.

## In a real project: argoproj/argo-rollouts
Kubernetes controller for careful releases, written in Go.

- What it does: The new version starts beside the old one behind a preview address. When all its copies are ready and the optional tests and pause are over, the controller points the active service to the new version. The old version keeps running for a while.
- Limits: It switches stateless copies inside one cluster, not a whole environment. Both versions use the same database, so its structure must fit both.
- No switch before the new version is fully ready. An aborted release points the service back to the stable version. https://github.com/argoproj/argo-rollouts/blob/0c1c2cd923e0/rollout/service.go#L94-L121
- The switch is one change of the service selector, which decides the copies that get traffic. https://github.com/argoproj/argo-rollouts/blob/0c1c2cd923e0/rollout/service.go#L55-L75
- 2021-06-16 (issue): "changing service selectors introduces a window of opportunity for TargetGroup targets to be innacurate" The switch is one step in Kubernetes, but an outside load balancer learns of it later. If the old version stops too early, requests fail. https://github.com/argoproj/argo-rollouts/issues/1283
- 2021-07-14 (pull request, merged): "will verify the AWS target group for the active service is correctly targeting the correct pod endpoints" The answer for AWS: after the switch, ask the load balancer itself whether it points to the new version. https://github.com/argoproj/argo-rollouts/pull/1348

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
