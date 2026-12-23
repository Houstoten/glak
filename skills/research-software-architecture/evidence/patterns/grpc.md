# gRPC

Enable high-performance typed service-to-service communication via HTTP/2 and Protocol Buffers binary serialization with automatic polyglot code generation from .proto contract definitions.

Also called: Google Remote Procedure Call, gRPC Remote Procedure Call, Protocol Buffers RPC

## Seen in these pages
- [Choose an API style: REST, GraphQL, gRPC or messages](../choose-an-api-style.md): Defines calls and messages in one file and generates client and server code.

## Problem
Modern microservice architectures require frequent, low-latency communication between services written in different programming languages.

## How it works
Adopt gRPC as the interservice communication protocol, combining Protocol Buffers as the interface definition language, HTTP/2 as the transport, and automatic code generation for type-safe client and server stubs. Service teams define their interface contracts in .proto files specifying service methods, request and response message types, and field schemas using a compact, language-neutral syntax.

## Fits when
- Internal microservice-to-microservice communication where latency and throughput are critical
- Polyglot environments where services in Go, Java, Python, and C++ need type-safe interoperability without hand-written client libraries
- Real-time streaming requirements such as live data feeds, telemetry ingestion, IoT sensor data, or chat systems
- High-throughput systems processing more than 1000 RPS between service pairs where JSON serialization overhead becomes significant

## Leave it out when
- Public-facing APIs consumed by browsers where HTTP/1.1 REST with JSON is universally supported
- Simple CRUD APIs where REST's resource-oriented model maps naturally to the domain
- Loosely-coupled integrations with third-party services where REST's ubiquity and human readability matter
- APIs requiring aggressive intermediary caching through CDN-friendly GET endpoints

## Costs
- Limited browser support requires gRPC-Web with an Envoy proxy, and even then only unary and server-streaming patterns are available
- Both client and server require identical proto definitions, creating deployment coordination requirements absent in schema-optional REST
- Binary payloads cannot be inspected with standard HTTP debugging tools like curl or browser dev tools, requiring specialized tooling such as grpcurl or server reflection
- HTTP/2 binary framing and multiplexing make intermediary caching (CDNs, reverse proxies) significantly harder than REST's cache-friendly GET semantics

## Instead of it
- [GraphQL](graphql.md): Expose a strongly-typed, single-endpoint API that lets clients declaratively request exactly the data they need, eliminating over-fetching and under-fetching across diverse consumers.
- [REST](rest.md): Define a uniform, stateless, resource-oriented interface over HTTP so that distributed components communicate via self-descriptive messages without coupling to each other's internals.
- [WebSocket](websocket.md): Establish a persistent full-duplex channel over a single TCP connection, enabling bidirectional real-time data exchange between client and server without repeated HTTP overhead.
- [Server-Sent Events](server-sent-events.md): Push real-time updates from server to client over a persistent unidirectional HTTP connection using the browser-native EventSource API and text/event-stream protocol.
- [Message Broker](message-broker.md): Route, persist, and deliver messages between decoupled producers and consumers through a centralized intermediary that handles queuing, topic-based fan-out, delivery guarantees, and backpressure.
- [WebRTC](webrtc.md): Enable direct peer-to-peer audio, video, and arbitrary data exchange between browsers using standardized APIs with built-in NAT traversal and encryption.

## Does not go with
- [Serverless](serverless.md): Delegate infrastructure management to cloud providers, running business logic in ephemeral event-triggered functions and managed services to eliminate server provisioning.

## Often used together in the pages
[Load Balancing](load-balancing.md), [Service Layer](service-layer.md), [API Versioning](api-versioning.md), [Backend for Frontend](backend-for-frontend.md), [GraphQL](graphql.md), [Message Broker](message-broker.md)
