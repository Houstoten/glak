# WebSocket

Establish a persistent full-duplex channel over a single TCP connection, enabling bidirectional real-time data exchange between client and server without repeated HTTP overhead.

Also called: WebSocket Protocol, WS, WSS, RFC 6455

## Seen in these pages
- [Let several people edit the same document at the same time](../edit-one-document-together.md): Carries edits in both directions with little delay. Polling is a slower substitute and needs the same rules.
- [Show changes in open browser tabs at once, without gaps after a lost connection](../push-live-updates-to-browsers.md): Keeps a channel open from server to browser. Server-sent events or long polling can fill this role when data flows one way.
- [Talk with a voice assistant in real time](../talk-with-a-voice-assistant-in-real-time.md): Carries sound between servers, for example from a telephone provider that streams calls.

## Problem
Traditional HTTP follows a request-response paradigm where the client must initiate every exchange, the connection closes after each response, and each new request carries full headers. This creates three critical problems for real-time applications.

## How it works
WebSocket resolves these problems through a protocol upgrade mechanism. The client sends a standard HTTP GET request with an Upgrade header set to websocket and a cryptographic nonce in Sec-WebSocket-Key. The server responds with HTTP 101 Switching Protocols and a computed Sec-WebSocket-Accept value derived from the nonce. After this single handshake, the HTTP connection transforms into a persistent WebSocket connection where both parties can send frames independently at any time.

## Fits when
- Real-time chat and instant messaging systems requiring sub-second message delivery
- Multiplayer online games where game state must synchronize across players with minimal latency
- Live financial trading platforms displaying real-time price feeds and order book updates
- Collaborative editing tools where multiple users modify shared state simultaneously

## Leave it out when
- Simple CRUD applications with standard request-response data access
- Static content delivery or occasional data fetches where HTTP suffices
- One-directional server-to-client updates where Server-Sent Events provide lower complexity
- High-volume file uploads or downloads better served by HTTP streaming

## Costs
- Stateful connections complicate horizontal scaling requiring sticky sessions or shared state stores or pub/sub message routing
- Resource exhaustion risk as each open connection consumes server memory and a file descriptor even when idle
- No automatic reconnection unlike SSE requiring manual reconnection logic with state recovery
- N-squared message amplification in peer-aware topologies where 100 users create 10000 possible message interactions

## Instead of it
- [Push Notifications](push-notifications.md): The person does not have the application open.
- [Resumable Event Stream](resumable-event-stream.md): Only the server sends, and a lost connection must continue where it stopped.
- [Actor Model](actor-model.md): Structure concurrent systems as isolated lightweight actors that communicate exclusively through asynchronous message passing, eliminating shared mutable state.
- [gRPC](grpc.md): Enable high-performance typed service-to-service communication via HTTP/2 and Protocol Buffers binary serialization with automatic polyglot code generation from .proto contract definitions.
- [Message Broker](message-broker.md): Route, persist, and deliver messages between decoupled producers and consumers through a centralized intermediary that handles queuing, topic-based fan-out, delivery guarantees, and backpressure.
- [REST](rest.md): Define a uniform, stateless, resource-oriented interface over HTTP so that distributed components communicate via self-descriptive messages without coupling to each other's internals.

## Does not go with
- [Serverless](serverless.md): Delegate infrastructure management to cloud providers, running business logic in ephemeral event-triggered functions and managed services to eliminate server provisioning.

## Often used together in the pages
[Idempotent Operations](idempotent-operations.md), [Resumable Event Stream](resumable-event-stream.md), [Snapshot Then Subscribe](snapshot-then-subscribe.md), [Subscription Authorization](subscription-authorization.md), [Offline-First Architecture](offline-first.md), [Atomic Read-Modify-Write](atomic-read-modify-write.md)
