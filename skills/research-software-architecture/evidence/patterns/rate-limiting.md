# Rate Limiting

Control the frequency of client requests to a service within a time window, protecting infrastructure from overload, abuse, and resource exhaustion while ensuring fair access across consumers.

Also called: Request Throttling, API Rate Limiting, Request Quota Enforcement

## Seen in these pages
- [Put nothing, a proxy, an API gateway or a backend per frontend between clients and services](../choose-an-api-gateway-or-a-backend-per-frontend.md): Stops one caller from using all capacity. A gateway is a good place for the general limit.
- [Sign users in with single sign-on and keep them signed in safely](../login-and-sessions.md): Slow down repeated login attempts and token guesses.
- [Tell people about events without flooding them](../notify-people-without-flooding-them.md): Sets an upper limit of emails per person and day, as protection when another rule fails.
- [Let clients page through a large, changing list](../paginate-large-lists.md): Limit how fast one client can walk the whole list.
- [Rate-limit a public API](../rate-limit-a-public-api.md): Defines the quota (key, count, window), decides allow or reject, and returns 429 with the wait time.
- [Accept webhooks from another company without losing, faking or repeating them](../receive-webhooks-safely.md): Limits unverified or excessive callbacks before they cause expensive work.
- [Show reports and dashboards without slowing the live application](../reports-without-slowing-the-live-app.md): Limits how many heavy reports and exports one customer can run at the same time.
- [Shed load under pressure](../shed-load-under-pressure.md): Adds fixed quotas per caller, which apply even when the server is not overloaded.
- [Let users upload large files straight to object storage](../upload-large-files-directly-to-storage.md): Limits how many URLs and how much space one user can claim, because the bytes no longer pass through your servers.

## Problem
Uncontrolled request traffic from clients can exhaust backend resources, trigger cascading failures across dependent services, and degrade the experience for all consumers.

## How it works
Enforce per-client or per-tenant request quotas using a rate limiting algorithm applied at the API gateway or application middleware layer. Track request counters or tokens in a fast shared data store such as Redis for distributed deployments. Choose an algorithm based on burst tolerance and accuracy requirements: token bucket for burst-tolerant steady-state enforcement, leaky bucket for smooth constant-rate processing, fixed window counter for simplicity, sliding window log for precision, or sliding window counter for the best balance of accuracy and performance.

## Fits when
- Public-facing APIs exposed to untrusted or unauthenticated clients
- Multi-tenant systems where one tenant must not starve others of capacity
- Services with metered or paid usage tiers requiring quota enforcement
- Protection against brute-force authentication or enumeration attacks

## Leave it out when
- Internal service-to-service calls within a trusted network with stable traffic
- Systems where all clients have predictable, low-volume request patterns
- Latency-critical paths where counter lookup overhead is unacceptable
- Single-user applications with no multi-tenancy or abuse concerns

## Costs
- Legitimate users may be temporarily blocked during traffic spikes
- Distributed counter synchronization adds operational complexity and latency
- Algorithm tuning requires analysis of traffic patterns and burst characteristics
- Boundary burst problem in fixed window implementations can temporarily double throughput

## Instead of it
- [Bulkhead](bulkhead.md): One slow dependency or job type must not use up all workers.
- [Load Shedding](load-shedding.md): The whole system is too busy, whoever is calling.
- [Fair Queuing](fair-queuing.md): Share scarce capacity between clients by queuing each one separately and serving the queues in turn, so a busy client mostly delays itself.
- [Web Application Firewall](web-application-firewall.md): Inspect HTTP requests before they reach the application and block those that match rules for known attacks, bad sources or too many requests.

## Often used together in the pages
[Timeout](timeout.md), [Retry](retry.md), [Idempotent Operations](idempotent-operations.md), [Task Queues](task-queues.md), [Reverse Proxy](reverse-proxy.md), [API Gateway](api-gateway.md)
