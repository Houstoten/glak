# WebSocket

Establish a persistent full-duplex channel over a single TCP connection, enabling bidirectional real-time data exchange between client and server without repeated HTTP overhead.

Also called: WebSocket Protocol, WS, WSS, RFC 6455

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
