# Connection Pooling

Maintain a cache of reusable database connections to eliminate per-request connection overhead and enforce resource limits on downstream datastores.

Also called: Database Connection Pooling, Resource Pooling, Connection Cache

## Seen in these pages
- [Choose where to run an application: one server, managed platform, Kubernetes or functions](../choose-where-to-run-an-application.md): Limits database connections when many copies of the application run.
- [Read from database replicas without hiding a user's own changes](../read-replicas-without-stale-reads.md): Keep separate, bounded pools for the primary and the replicas.

## Problem
Establishing a database connection is a multi-step, resource-intensive operation involving TCP handshake, TLS negotiation, authentication, and server-side memory allocation. In PostgreSQL, each connection forks a new OS process via the postmaster. This overhead ranges from 20-50ms on local networks to 200ms+ for remote databases.

## How it works
Pre-create a configurable number of database connections at application startup and store them in a thread-safe data structure. When application code needs to execute a query, it borrows a connection from the pool rather than creating one. After the operation completes, the connection is returned to the pool for reuse rather than being closed. The pool manages the full connection lifecycle: creation, validation, lending, reclamation, idle timeout, and eventual destruction.

## Fits when
- Any application making repeated database queries where connection setup cost is significant
- High-concurrency services handling hundreds or thousands of requests per second
- Microservices with database-per-service where each service needs efficient connection management
- Multi-tenant systems requiring connection isolation or tenant-aware routing through a shared pool

## Leave it out when
- Single-user CLI tools or batch scripts with one sequential connection where pooling overhead adds unnecessary complexity
- Embedded databases like SQLite that do not support concurrent connections
- Extremely short-lived processes where pool initialization cost exceeds the benefit of reuse
- Databases with native connection multiplexing that handle pooling internally

## Costs
- Connection leaks from unreturned connections drain the pool over time, eventually causing pool exhaustion
- Incorrect pool sizing causes either bottlenecks (too small) or database overload (too large), requiring empirical tuning
- Connections may become stale between return and next borrow due to network partitions or database restarts
- Implicit resource contention under high load creates invisible bottlenecks that are difficult to diagnose without pool metrics

## Needs
- [Timeout](timeout.md): A full pool must refuse after a while and not wait for ever.

## Often used together in the pages
[Task Queues](task-queues.md), [Serverless](serverless.md), [Twelve-Factor Config](twelve-factor-config.md), [Content Delivery Network (CDN)](cdn.md), [Horizontal Scaling](horizontal-scaling.md), [Scale to Zero](scale-to-zero.md)
