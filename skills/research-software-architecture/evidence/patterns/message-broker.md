# Message Broker

Route, persist, and deliver messages between decoupled producers and consumers through a centralized intermediary that handles queuing, topic-based fan-out, delivery guarantees, and backpressure.

Also called: Message-Oriented Middleware, MOM, Messaging Middleware, Asynchronous Message Broker

## Seen in these pages
- [Choose an API style: REST, GraphQL, gRPC or messages](../choose-an-api-style.md): Keeps messages until the receivers have handled them.
- [Take in a stream of events and count each one once, even after crashes and resends](../ingest-events-without-double-counting.md): Stores accepted events durably and in order within a partition, so that a worker can read them again after a crash. Needed when the volume is too high to insert each event directly.

## Problem
In distributed systems, services must exchange data asynchronously but direct point-to-point connections create O(n-squared) coupling where every sender must know every receiver's address, protocol, and availability window. Adding or removing a participant forces changes across all connected services.

## How it works
Introduce a dedicated Message Broker — a centralized intermediary process — between producers and consumers. Producers publish messages to the broker using a standard protocol (AMQP, MQTT, or a proprietary API) without knowledge of which consumers exist. The broker receives each message, validates its envelope, optionally transforms or enriches it, and routes it to the appropriate destination based on configurable rules: direct queue delivery for point-to-point workloads, topic or exchange-based fan-out for publish-subscribe scenarios, and content-based routing for conditional dispatch.

## Fits when
- Microservices needing reliable asynchronous inter-service communication
- Event-driven architectures broadcasting domain events to multiple consumers
- Long-running background job processing and task queue workloads
- Integration of heterogeneous systems across different protocols and platforms

## Leave it out when
- Simple monolithic application with in-process method calls between modules
- Latency-critical hot paths requiring sub-millisecond response times
- Small systems with fewer than three services where direct HTTP calls suffice
- Request-response interactions requiring immediate synchronous results

## Costs
- Additional infrastructure component requiring provisioning, monitoring, and capacity planning
- Message ordering not guaranteed across partitions without explicit configuration
- Eventual consistency between publish and consume introduces potential data staleness
- Single point of failure without clustering and replication across availability zones

## Instead of it
- [gRPC](grpc.md): Enable high-performance typed service-to-service communication via HTTP/2 and Protocol Buffers binary serialization with automatic polyglot code generation from .proto contract definitions.
- [REST](rest.md): Define a uniform, stateless, resource-oriented interface over HTTP so that distributed components communicate via self-descriptive messages without coupling to each other's internals.
- [WebSocket](websocket.md): Establish a persistent full-duplex channel over a single TCP connection, enabling bidirectional real-time data exchange between client and server without repeated HTTP overhead.
- [Server-Sent Events](server-sent-events.md): Push real-time updates from server to client over a persistent unidirectional HTTP connection using the browser-native EventSource API and text/event-stream protocol.
- [Webhooks](webhooks.md): Tell another organisation's system about an event by sending a signed HTTP request to a URL it registered, and retry until it confirms receipt.

## Often used together in the pages
[Load Balancing](load-balancing.md), [Service Layer](service-layer.md), [API Versioning](api-versioning.md), [Backend for Frontend](backend-for-frontend.md), [GraphQL](graphql.md), [gRPC](grpc.md)
