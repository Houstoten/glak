# Serverless

Delegate infrastructure management to cloud providers, running business logic in ephemeral event-triggered functions and managed services to eliminate server provisioning.

Also called: Functions-as-a-Service, FaaS, Backend-as-a-Service

## Seen in these pages
- [Choose where to run an application: one server, managed platform, Kubernetes or functions](../choose-where-to-run-an-application.md): Runs short work on demand and costs little when nothing happens.

## Problem
Organizations building distributed applications must provision, patch, scale, and monitor server infrastructure, consuming engineering effort that delivers no direct business value. Traditional server-based deployments suffer from poor utilization during low-traffic periods and capacity crunches during traffic spikes.

## How it works
Split application responsibilities across two complementary abstractions. First, replace commodity server-side components (authentication, database, messaging) with fully managed third-party Backend-as-a-Service (BaaS) offerings such that clients interact with these services directly. Second, implement application-specific logic as stateless, event-triggered Functions-as-a-Service (FaaS) deployed to an ephemeral compute platform. The platform provisions containers on demand, executes the function, then tears them down.

## Fits when
- Event-driven asynchronous processing workloads such as file uploads, stream processing, and webhooks
- Applications with highly variable, spiky, or unpredictable traffic patterns
- Lightweight REST APIs and microservice backends with modest per-request compute needs
- Scheduled tasks and cron-like automation jobs

## Leave it out when
- Low-latency real-time systems where cold-start delays are unacceptable such as trading platforms
- Long-running batch processes or workflows exceeding function execution time limits
- Stateful applications requiring persistent in-process state or large in-memory caches
- Systems requiring full vendor independence or on-premises deployment

## Costs
- Vendor lock-in — deep dependency on provider-specific APIs, triggers, and runtime behaviors makes migration costly
- Cold-start latency — functions not recently invoked incur container startup delays of hundreds of milliseconds to seconds
- Execution time limits — functions constrained to short durations (typically 5-15 minutes) making them unsuitable for long-running processes
- Statelessness requirement — no persistent in-process state between invocations, all state must be externalized

## Instead of it
- [Modular Monolith](modular-monolith.md): Organize a single-deployment-unit application into loosely coupled, domain-oriented modules with enforced boundaries and stable facade APIs.
- [Monolith](monolith.md): Build and release the whole application as one unit, so that parts call each other directly and usually share one database.
- [N-Tier Architecture](n-tier-architecture.md): Run the user interface, the business logic and the data store as separate parts on the network, so that each can be scaled and protected on its own.
- [Server-Side Rendering (SSR)](server-side-rendering.md): Generate complete HTML on the server for each request, delivering fully rendered pages that are immediately visible, crawlable, and accessible before client-side JavaScript executes.
- [Task Queues](task-queues.md): Decouple work submission from execution by buffering tasks in a persistent queue and dispatching them to a scalable pool of competing workers that process items asynchronously off the request path.
- [Event Loop](event-loop.md): Continuously monitor an event queue and dispatch each incoming event to its registered handler on a single thread, enabling high-concurrency non-blocking I/O without thread-per-connection overhead.

## Does not go with
- [Service Mesh](service-mesh.md): Deploy coordinated sidecar proxies alongside microservices to handle discovery, load balancing, mTLS, observability, and resiliency as a shared infrastructure layer.
- [WebSocket](websocket.md): Establish a persistent full-duplex channel over a single TCP connection, enabling bidirectional real-time data exchange between client and server without repeated HTTP overhead.
- [gRPC](grpc.md): Enable high-performance typed service-to-service communication via HTTP/2 and Protocol Buffers binary serialization with automatic polyglot code generation from .proto contract definitions.

## Often used together in the pages
[Connection Pooling](connection-pooling.md), [Twelve-Factor Config](twelve-factor-config.md), [Content Delivery Network (CDN)](cdn.md), [Horizontal Scaling](horizontal-scaling.md), [Scale to Zero](scale-to-zero.md), [Database Backup and Restore](database-backup.md)
