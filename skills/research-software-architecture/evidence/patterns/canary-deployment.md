# Canary Deployment

Reduce release risk by routing a small percentage of production traffic to the new version, monitoring metrics, and incrementally promoting or rolling back based on observed health.

Also called: Canary Release, Incremental Rollout, Phased Rollout, Progressive Delivery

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
