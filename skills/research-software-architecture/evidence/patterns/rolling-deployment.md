# Rolling Deployment

Replace running instances a few at a time, waiting for each new one to be ready, so that enough instances always serve traffic.

Also called: Rolling Update, Rolling Restart

## Seen in these pages
- [Build and release software through a fast and safe pipeline](../build-a-deploy-pipeline.md): Replaces old copies step by step, so old and new code run at the same time for a while.
- [Remove code, jobs, endpoints and columns that look unused](../remove-code-that-looks-unused.md): The reason for separate steps. During a release old and new versions run together, and the old one still uses what the new one no longer needs.
- [Restart without dropping requests](../restart-without-dropping-requests.md): Keeps enough ready instances at every moment. On a single host, socket-handoff can take its place.

## Problem
Stopping all instances to install a new version causes an outage. A second full environment avoids that but doubles the capacity needed. Replacing instances in place is cheap, but if old ones stop before new ones can serve, capacity drops, and if the new version is broken, the rollout can replace every healthy instance with a broken one.

## How it works
Set two limits: how many instances may be missing and how many extra may run. Start new instances within the second limit, wait until they are ready and have stayed ready for a while, then drain and stop the same number of old ones. Repeat until all are replaced. If new instances do not become ready, the rollout stops by itself and the old ones keep serving. Rolling back is the same process with the old version. During the whole rollout, and again during a rollback, both versions serve users and share databases, queues, caches and sessions.

## Fits when
- Several interchangeable instances run behind a load balancer or read from a queue
- Consecutive versions can run together
- Routine releases where readiness and basic alarms are enough evidence

## Leave it out when
- Only one instance may run at a time; stop it first and accept a short gap, or use leader-election
- One host with one process and no room for a second address; use socket-handoff
- Going back must take seconds; use blue-green-deployment or a feature-toggle
- A bad version is costly and starts normally; use canary-deployment

## Costs
- Two versions run together for minutes or hours, on every release
- Going back takes as long as going forward and does not undo data changes
- Each user may meet both versions in turn
- Errors that readiness does not see reach the whole fleet

## Instead of it
- [Blue-Green Deployment](blue-green-deployment.md): Eliminate deployment downtime by maintaining two identical production environments and switching traffic atomically between them, enabling instant rollback to the previous version.
- [Canary Deployment](canary-deployment.md): Reduce release risk by routing a small percentage of production traffic to the new version, monitoring metrics, and incrementally promoting or rolling back based on observed health.
- [Socket Handoff](socket-handoff.md): Give the open listening socket of a running server to its replacement on the same host, so that the port accepts connections during the whole restart.

## Needs
- [Health Check](health-check.md): Expose dedicated HTTP endpoints that report a service's operational status so orchestrators, load balancers, and monitoring systems can detect failures and route traffic only to healthy instances.
- [Graceful Shutdown](graceful-shutdown.md): Intercept termination signals, stop accepting new connections, drain in-flight requests within a bounded deadline, release resources, and exit cleanly for zero-downtime deployments.

## Often used together in the pages
[Expand-Contract Migration](expand-contract-migration.md), [Feature Toggle](feature-toggle.md), [Health Check](health-check.md), [Fan-Out / Fan-In](fan-out-fan-in.md), [Content-Addressable Storage](content-addressable-storage.md), [Automated Rollback](automated-rollback.md)
