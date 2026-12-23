# Backend for Frontend

Dedicate a separate backend service to each frontend client type, tailoring API responses, aggregation logic, and platform optimizations to that client's data and latency needs.

Also called: BFF, BFF Pattern, Backends for Frontends

## Seen in these pages
- [Put nothing, a proxy, an API gateway or a backend per frontend between clients and services](../choose-an-api-gateway-or-a-backend-per-frontend.md): Joins and shapes data for one kind of client, next to the team that builds this client.
- [Choose an API style: REST, GraphQL, gRPC or messages](../choose-an-api-style.md): Offers one combined call for a screen of one client. Often a smaller answer to "too many requests" than a new API style.

## Problem
When multiple client types — web browsers, mobile applications, IoT devices, third-party integrations — consume a shared microservices backend through a single general-purpose API, conflicting requirements accumulate.

## How it works
Introduce a dedicated backend service for each user-experience type — one BFF per client platform (web, mobile, third-party). Each BFF is owned and operated by the same team that builds its corresponding frontend, giving that team full autonomy over language selection, release cadence, and feature integration. The BFF aggregates calls to downstream microservices, shapes response payloads for its specific client, handles platform-specific optimizations (caching, pagination, compression), and manages client-facing authentication flows.

## Fits when
- Multiple distinct client types with divergent data, latency, and interaction requirements
- Microservices architecture requiring server-side aggregation of multiple downstream calls per user request
- Frontend and backend teams are organizationally separate and need independent release cadences
- Platform-specific optimizations such as mobile caching or desktop data prefetching are required

## Leave it out when
- Single client type interacts with the backend offering no diversity benefit
- Client interfaces make identical or nearly identical requests to the backend
- Simple monolithic application where a single API gateway or direct calls suffice
- GraphQL with frontend-specific resolvers already provides per-client query shaping

## Costs
- Operational overhead from deploying, monitoring, scaling, and securing multiple backend services
- Code duplication across BFFs for similar aggregation or transformation logic
- Additional network hop introduces latency compared to direct client-to-service communication
- Risk of business logic leaking into the BFF layer instead of staying in downstream services

## Instead of it
- [GraphQL](graphql.md): Expose a strongly-typed, single-endpoint API that lets clients declaratively request exactly the data they need, eliminating over-fetching and under-fetching across diverse consumers.
- [Cross-Origin Resource Sharing](cors.md): Tell browsers which other websites may read the answers of your API, by response headers with a short list of allowed origins.

## Needs
- [API Gateway](api-gateway.md): Provide a unified entry point that routes, aggregates, and secures client requests to backend microservices, decoupling consumers from internal service topology and protocol details.

## Special form of
- [API Gateway](api-gateway.md): Provide a unified entry point that routes, aggregates, and secures client requests to backend microservices, decoupling consumers from internal service topology and protocol details.

## Often used together in the pages
[Load Balancing](load-balancing.md), [Service Layer](service-layer.md), [GraphQL](graphql.md), [Correlation ID Propagation](correlation-id-propagation.md), [Graceful Degradation](graceful-degradation.md), [Reverse Proxy](reverse-proxy.md)
