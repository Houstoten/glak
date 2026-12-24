# Graceful Shutdown

Intercept termination signals, stop accepting new connections, drain in-flight requests within a bounded deadline, release resources, and exit cleanly for zero-downtime deployments.

Also called: Graceful Termination, Connection Draining, Zero-Downtime Shutdown, Controlled Termination

## Seen in these pages
- [Choose where to run an application: one server, managed platform, Kubernetes or functions](../choose-where-to-run-an-application.md): Finishes or returns work in the time the platform allows before it stops a process.
- [Run background jobs with retries](../background-jobs-with-retries.md): Stops claiming on deploy and finishes or releases current jobs, so they need not wait for the lease to end.
- [Elect one leader among several servers](../elect-one-leader.md): Stops the work first and then releases the lease, so a planned restart does not wait for expiry.
- [Show changes in open browser tabs at once, without gaps after a lost connection](../push-live-updates-to-browsers.md): Closes connections in small groups during a deployment.
- [Restart without dropping requests](../restart-without-dropping-requests.md): Runs the stop sequence in order. Announce, keep serving, stop accepting, drain, clean up, exit.
- [Run background work in a desktop app](../run-a-background-process-in-a-desktop-app.md): Stops new work, saves what is needed, and ends every child process within a time limit.
- [Trace a request across services](../trace-a-request-across-services.md): Sends the spans still in the buffer, within a time limit, before a planned exit.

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

## Needs
- [Health Check](health-check.md): New traffic must stop before the process stops.

## Often used together in the pages
[Timeout](timeout.md), [Idempotent Operations](idempotent-operations.md), [Heartbeat and Lease](heartbeat-lease.md), [Retry](retry.md), [Task Queues](task-queues.md), [Fencing Token](fencing-token.md)
