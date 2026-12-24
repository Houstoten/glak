# Health Check

Expose dedicated HTTP endpoints that report a service's operational status so orchestrators, load balancers, and monitoring systems can detect failures and route traffic only to healthy instances.

Also called: Health Endpoint Monitoring, Health Check API, Liveness and Readiness Probes, Health Probe

## Seen in these pages
- [Build and release software through a fast and safe pipeline](../build-a-deploy-pipeline.md): Stops the release when new copies do not start or do not answer.
- [Decide what to log, measure and raise an alarm for](../decide-what-to-log-measure-and-alert-on.md): Tells the platform whether an instance can take traffic. It does not show that users succeed, so also check a real action from outside.
- [Elect one leader among several servers](../elect-one-leader.md): Restarts a leader that holds the role but can no longer renew it or make progress.
- [Let other people extend your product without breaking it](../extend-a-product-with-plugins.md): Finds plugins whose process is alive but no longer answers.
- [Know when an item that passes through several services is finished](../know-when-an-item-is-finished-across-services.md): Shows whether a worker makes progress, not only that it runs.
- [Read from database replicas without hiding a user's own changes](../read-replicas-without-stale-reads.md): Measure reachability and lag, stop using a replica whose lag exceeds the lifetime of a write record, and bring it back when it recovers.
- [Restart without dropping requests](../restart-without-dropping-requests.md): Reports "not ready" as soon as stopping begins, and "ready" only when a new instance can really serve.
- [Run models on your own or rented GPUs](../run-models-on-your-own-gpus.md): Reports ready only after the model is loaded and has answered one test request.

## Problem
A running service instance may appear operational at the process level — port open, PID alive — yet be unable to handle requests. Connection pools exhaust, threads deadlock, caches corrupt, or critical dependencies become unreachable.

## How it works
Implement graduated health check endpoints at well-known HTTP paths that perform increasing levels of verification. A shallow liveness endpoint (/live or /health) confirms the process is alive and the event loop is responsive without touching any dependency — it returns in single-digit milliseconds and exists solely to detect deadlocks and hangs. A deep readiness endpoint (/ready) validates connectivity to every critical dependency (database, cache, message broker, downstream services) and confirms the instance can actually serve business requests.

## Fits when
- Services running in container orchestrators that use probes for lifecycle management
- Load-balanced services needing automated traffic routing decisions based on instance health
- Microservices architectures with service discovery and dynamic instance registration
- Services with external dependency chains whose availability determines request-serving capability

## Leave it out when
- Single-process CLI tools or batch jobs without persistent network listeners
- Serverless functions where the platform manages instance lifecycle and cold starts transparently
- Development-only services where manual observation and log tailing suffice
- Extremely simple single-instance services where the cost of health infrastructure exceeds the risk

## Costs
- Correlated dependency failures can trigger cascading instance removal turning a partial outage into a fleet-wide one
- Deep health checks that probe dependencies create additional load on those dependencies during stress
- False positives from overly aggressive thresholds reduce available capacity unnecessarily
- Poorly tuned probe timing causes either unnecessary restarts or prolonged degradation windows

## Instead of it
- [Outlier Ejection](outlier-ejection.md): The server says it is healthy, but real requests to it fail.
- [Process Supervision](process-supervision.md): A stopped process on one machine must come back.
- [Heartbeat and Lease](heartbeat-lease.md): Give a process a claim that ends by itself unless the process keeps renewing it, so that work held by a crashed or unreachable process becomes free again.

## Often used together in the pages
[Timeout](timeout.md), [Idempotent Operations](idempotent-operations.md), [Optimistic Concurrency Control](optimistic-concurrency-control.md), [Fan-Out / Fan-In](fan-out-fan-in.md), [Automated Rollback](automated-rollback.md), [Canary Deployment](canary-deployment.md)
