# Message Broker

Route, persist, and deliver messages between decoupled producers and consumers through a centralized intermediary that handles queuing, topic-based fan-out, delivery guarantees, and backpressure.

Also called: Message-Oriented Middleware, MOM, Messaging Middleware, Asynchronous Message Broker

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
