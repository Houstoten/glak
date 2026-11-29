# REST

Define a uniform, stateless, resource-oriented interface over HTTP so that distributed components communicate via self-descriptive messages without coupling to each other's internals.

Also called: Representational State Transfer, RESTful API, RESTful Architecture, HTTP API

## Problem
Distributed systems need a standardized way to expose and consume data and services across organizational, platform, and network boundaries. Without a uniform approach, each service-to-service or client-to-server integration requires bespoke contracts, tightly coupling consumers to provider implementations.

## How it works
Apply a set of architectural constraints that together yield the scalability, simplicity, modifiability, and visibility that characterize the web. First, enforce client-server separation so that clients and servers evolve independently. Second, require statelessness — each request carries all context needed to process it, enabling horizontal scaling since any server instance can handle any request. Third, mandate explicit cacheability labels on responses so that clients and intermediaries (CDNs, reverse proxies) can reuse responses, reducing latency and server load.

## Fits when
- Public-facing APIs requiring maximum client compatibility across platforms, languages, and organizational boundaries
- CRUD-dominated services where resources map naturally to HTTP methods
- Systems where HTTP caching through CDNs and reverse proxies is critical for performance and cost optimization
- Projects prioritizing developer experience and fast onboarding with the lowest learning curve API style

## Leave it out when
- High-performance internal service-to-service communication where latency and throughput demand binary protocols like gRPC
- Real-time bidirectional communication such as chat, gaming, or live dashboards requiring WebSockets or gRPC streaming
- Complex data retrieval with deeply nested relationships where over-fetching is significant and GraphQL is a better fit
- IoT or resource-constrained devices where binary protocols reduce bandwidth and CPU overhead

## Costs
- Over-fetching and under-fetching — fixed resource representations return unnecessary fields or require multiple round trips
- Chatty interfaces requiring many HTTP round trips for complex data retrieval each incurring network latency
- No built-in real-time support — request-response only, requiring WebSockets or polling for push-based delivery
- Versioning complexity where breaking changes demand URI, header, or media-type versioning strategies with competing trade-offs
