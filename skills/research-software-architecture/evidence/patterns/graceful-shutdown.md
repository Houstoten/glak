# Graceful Shutdown

Intercept termination signals, stop accepting new connections, drain in-flight requests within a bounded deadline, release resources, and exit cleanly for zero-downtime deployments.

Also called: Graceful Termination, Connection Draining, Zero-Downtime Shutdown, Controlled Termination

## Problem
When a server process terminates abruptly — whether from a crash, an uncaught exception, a kill signal, or container eviction — several failure modes converge. In-flight requests drop mid-processing, returning connection-reset errors to clients.

## How it works
Implement a multi-phase shutdown handler triggered by operating-system signals. At process startup register handlers for SIGTERM and SIGINT. When either signal arrives, set a shutdown flag immediately and begin a deterministic sequence. First, fail the health and readiness endpoints so the load balancer or orchestrator stops routing new traffic to this instance. In Kubernetes a preStop hook with a brief sleep of two to five seconds gives kube-proxy time to update iptables rules before the application stops accepting connections.

## Fits when
- HTTP, gRPC, or WebSocket servers deployed in containers or behind load balancers
- Services processing requests with non-trivial latency that cannot tolerate mid-request termination
- Applications holding persistent resources such as database connections, file handles, or distributed locks
- Any system requiring zero-downtime deployments or safe rolling updates

## Leave it out when
- Truly stateless serverless functions where the platform fully manages lifecycle
- Short-lived CLI tools or batch scripts with no concurrent in-flight work
- Development or testing environments where restart speed matters more than clean shutdown
- Systems designed around crash-only philosophy where restarts are the recovery mechanism

## Costs
- Adds process lifecycle management code that must be maintained and tested
- Keep-alive and long-lived connections require special handling such as idle socket tracking
- Container entrypoint must run the application as PID 1 or use an init process to forward signals
- Grace period tuning is application-specific — too short drops requests, too long slows deployments
