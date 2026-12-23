# REST

Define a uniform, stateless, resource-oriented interface over HTTP so that distributed components communicate via self-descriptive messages without coupling to each other's internals.

Also called: Representational State Transfer, RESTful API, RESTful Architecture, HTTP API

## Seen in these pages
- [Choose an API style: REST, GraphQL, gRPC or messages](../choose-an-api-style.md): Gives each kind of data an address and uses normal HTTP methods, status codes and caching.
- [Keep a growing HTTP API consistent](../keep-an-api-consistent.md): Gives the base rules. Addresses name things, HTTP methods say what happens, and status codes say how it went.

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

## Instead of it
- [Event-Driven Architecture](event-driven-architecture.md): Decouple system components by routing all inter-service communication through asynchronous events, enabling independent scaling, fault isolation, and real-time responsiveness.
- [GraphQL](graphql.md): Expose a strongly-typed, single-endpoint API that lets clients declaratively request exactly the data they need, eliminating over-fetching and under-fetching across diverse consumers.
- [gRPC](grpc.md): Enable high-performance typed service-to-service communication via HTTP/2 and Protocol Buffers binary serialization with automatic polyglot code generation from .proto contract definitions.
- [Message Broker](message-broker.md): Route, persist, and deliver messages between decoupled producers and consumers through a centralized intermediary that handles queuing, topic-based fan-out, delivery guarantees, and backpressure.
- [Request-Reply](request-reply.md): Get an answer through a message broker by sending a request with a reply address and an id, and matching the reply to the request by that id.
- [WebSocket](websocket.md): Establish a persistent full-duplex channel over a single TCP connection, enabling bidirectional real-time data exchange between client and server without repeated HTTP overhead.

## Often used together in the pages
[API Versioning](api-versioning.md), [OpenAPI Contract](openapi-contract.md), [Load Balancing](load-balancing.md), [Service Layer](service-layer.md), [Backend for Frontend](backend-for-frontend.md), [GraphQL](graphql.md)
