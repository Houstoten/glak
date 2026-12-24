# Canary Deployment

Reduce release risk by routing a small percentage of production traffic to the new version, monitoring metrics, and incrementally promoting or rolling back based on observed health.

Also called: Canary Release, Incremental Rollout, Phased Rollout, Progressive Delivery

## Seen in these pages
- [Build and release software through a fast and safe pipeline](../build-a-deploy-pipeline.md): Sends a small part of the traffic to the new version first. It is useful only with enough traffic and good measurements.
- [Roll out features gradually](../roll-out-features-gradually.md): Limits the risk of the build itself, which a flag cannot do.
- [Run models on your own or rented GPUs](../run-models-on-your-own-gpus.md): Sends a small share of requests to a new model, serving program or driver version before all requests.
- [Find out whether a prompt or model change makes the answers better](../test-the-quality-of-model-answers.md): Gives the new version to a few users first, because the test cases never cover everything.
- [Upgrade a major framework version or replace a dead dependency](../upgrade-a-framework-or-replace-a-dependency.md): Gives the new version to a small part of the traffic first, so problems that tests miss affect few users.

## Problem
Deploying a new application version to the entire production fleet at once exposes all users to potential regressions, performance degradation, or unexpected failures simultaneously.

## How it works
Deploy the new version alongside the current stable version but initially route only a small percentage of production traffic to it — the canary. Instrument both canary and baseline with identical observability (metrics, logs, traces) and continuously compare key health indicators such as error rates, latency percentiles, and business KPIs. A promotion controller evaluates canary metrics against predefined thresholds at each stage.

## Fits when
- High-traffic services where a full-fleet failure would cause significant business or user impact
- Production traffic patterns cannot be adequately replicated in staging environments
- Organizations with mature observability stacks capable of real-time metric comparison
- Microservice architectures where individual services can be deployed and versioned independently

## Leave it out when
- Low-traffic applications where canary sample size is too small for statistically significant analysis
- Systems where multiple concurrent versions cause irreconcilable data consistency issues
- Teams lacking monitoring and alerting infrastructure maturity to support real-time metric comparison
- Time-critical deployments such as urgent security patches requiring immediate full rollout

## Costs
- Operationally more complex than blue-green or rolling updates requiring traffic splitting infrastructure
- Multiple concurrent versions complicate debugging, log correlation, and database schema management
- Full rollout takes longer (hours to days) compared to blue-green instant atomic switch
- May not catch issues that only manifest under full production load since canary receives a fraction

## Instead of it
- [Parallel Run](parallel-run.md): You must prove that new results equal old ones before users see them.
- [Prompt Versioning](prompt-versioning.md): Treat each prompt as a versioned immutable artifact bundled with its model and sampling parameters, fetched at runtime by a mutable label so rollout, A/B testing, eval gating, and rollback happen without redeploying code.
- [Blue-Green Deployment](blue-green-deployment.md): Eliminate deployment downtime by maintaining two identical production environments and switching traffic atomically between them, enabling instant rollback to the previous version.
- [Rolling Deployment](rolling-deployment.md): Replace running instances a few at a time, waiting for each new one to be ready, so that enough instances always serve traffic.

## Needs
- [Health Check](health-check.md): Something must notice that the first servers are bad.

## Often used together in the pages
[Expand-Contract Migration](expand-contract-migration.md), [Feature Toggle](feature-toggle.md), [Automated Rollback](automated-rollback.md), [Health Check](health-check.md), [Metrics Collection](metrics-collection.md), [Trunk-Based Development](trunk-based-development.md)
