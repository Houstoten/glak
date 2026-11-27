# Serverless

Delegate infrastructure management to cloud providers, running business logic in ephemeral event-triggered functions and managed services to eliminate server provisioning.

Also called: Functions-as-a-Service, FaaS, Backend-as-a-Service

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
