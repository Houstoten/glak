# Health Check

Expose dedicated HTTP endpoints that report a service's operational status so orchestrators, load balancers, and monitoring systems can detect failures and route traffic only to healthy instances.

Also called: Health Endpoint Monitoring, Health Check API, Liveness and Readiness Probes, Health Probe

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
