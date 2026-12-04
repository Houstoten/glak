# Rate Limiting

Control the frequency of client requests to a service within a time window, protecting infrastructure from overload, abuse, and resource exhaustion while ensuring fair access across consumers.

Also called: Request Throttling, API Rate Limiting, Request Quota Enforcement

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
