# API Gateway

Provide a unified entry point that routes, aggregates, and secures client requests to backend microservices, decoupling consumers from internal service topology and protocol details.

Also called: API Gateway Pattern, Edge Gateway, Backend for Frontend Gateway, BFF Gateway

## Seen in these pages
- [Put nothing, a proxy, an API gateway or a backend per frontend between clients and services](../choose-an-api-gateway-or-a-backend-per-frontend.md): Gives all services one address, and does the general work of routing, key checks, limits and access logs.
- [Rate-limit a public API](../rate-limit-a-public-api.md): Gives the check one home when many services share the same quota.

## Problem
When client applications interact directly with a microservices backend, each consumer must discover and call multiple fine-grained service endpoints, handle disparate protocols, and implement cross-cutting concerns like authentication and rate limiting independently.

## How it works
Introduce a dedicated reverse-proxy layer — the API Gateway — between external consumers and internal services. The gateway accepts all inbound requests through a single stable URL, applies cross-cutting policies (authentication, TLS termination, throttling, logging), and dispatches each request to the appropriate backend service or fans out across multiple services to aggregate a composite response. Route definitions are declarative so that backend topology changes require only gateway configuration updates, not client changes.

## Fits when
- Multiple client types (web, mobile, third-party) consuming the same microservices backend
- Need to aggregate responses from several services into a single client call
- Cross-cutting concerns (auth, rate limiting, logging) must be enforced uniformly
- Internal services use non-client-friendly protocols (gRPC, AMQP) requiring translation

## Leave it out when
- Simple monolithic application with a single client and a single backend
- Internal service-to-service communication where a service mesh is more appropriate
- Latency-critical hot paths where even a single additional hop is unacceptable
- Small team with fewer than three microservices where direct communication suffices

## Costs
- Introduces an additional network hop adding latency to every request path
- Creates a potential single point of failure if not deployed with redundancy and health checks
- Risk of evolving into a monolithic orchestration layer if business logic leaks into the gateway
- Requires ongoing maintenance of routing rules as services are added or changed

## Instead of it
- [Reverse Proxy](reverse-proxy.md): Put one web server in front of the application servers, so that HTTPS, static files, routing and slow clients are handled in one place.
- [Service Mesh](service-mesh.md): Deploy coordinated sidecar proxies alongside microservices to handle discovery, load balancing, mTLS, observability, and resiliency as a shared infrastructure layer.

## Needs
- [Rate Limiting](rate-limiting.md): Control the frequency of client requests to a service within a time window, protecting infrastructure from overload, abuse, and resource exhaustion while ensuring fair access across consumers.

## Often used together in the pages
[Reverse Proxy](reverse-proxy.md), [Timeout](timeout.md), [Rate Limiting](rate-limiting.md), [Correlation ID Propagation](correlation-id-propagation.md), [Graceful Degradation](graceful-degradation.md), [Load Balancing](load-balancing.md)
