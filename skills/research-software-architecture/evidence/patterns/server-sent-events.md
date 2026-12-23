# Server-Sent Events

Push real-time updates from server to client over a persistent unidirectional HTTP connection using the browser-native EventSource API and text/event-stream protocol.

Also called: SSE, EventSource, Event Stream, text/event-stream

## Seen in these pages
- [Choose an API style: REST, GraphQL, gRPC or messages](../choose-an-api-style.md): Advised for streams from server to browser. The Memos example uses it for live updates.
- [Show changes in open browser tabs at once, without gaps after a lost connection](../push-live-updates-to-browsers.md): The page names it as a way to fill the channel role when data flows only from server to browser.

## In a real project: argoproj/argo-cd
Tool that keeps Kubernetes clusters equal to configuration in Git. Its web page shows live state.

- What it does: The browser opens an EventSource and receives changes of applications, resource trees and logs. User actions go through normal HTTP requests, so one direction is enough.
- Limits: EventSource hides the HTTP status when it fails, so the page sends a second request to learn the reason. Over HTTP/1.1 every open stream uses one of the few connections a browser allows for a site.
- The stream is opened once and closed when the page no longer needs it. The comment explains the connection problem. https://github.com/argoproj/argo-cd/blob/2d664c810985/ui/src/app/shared/services/requests.ts#L76-L124
- One use: the live tree of resources. https://github.com/argoproj/argo-cd/blob/2d664c810985/ui/src/app/shared/services/applications-service.ts#L176-L180
- 2026-05-15 (issue): "Argocd hangs the browser tabs after opening more than one application in a new tab" A user met the connection limit. The code comment names the cause: an extra request had doubled the open streams. Serve streams over HTTP/2 or share one between tabs. https://github.com/argoproj/argo-cd/issues/27877

## Problem
Traditional HTTP follows a strict request-response cycle where the client must initiate every data exchange. When an application needs to reflect server-side state changes in real time — new notifications arriving, stock prices updating, LLM tokens streaming word by word — the client has limited options.

## How it works
Server-Sent Events uses a standard HTTP response with Content-Type set to text/event-stream that the server deliberately never closes. The client opens the connection using the browser-native EventSource API, which parses incoming events as they arrive over the wire. Each event is a plain-text block delimited by double newlines, with optional fields for event type (event:), payload (data:), unique identifier (id:), and reconnection interval (retry:). Because SSE operates over standard HTTP, it passes transparently through firewalls, proxies, CDNs, and API gateways.

## Fits when
- Server-to-client push is the primary data flow — live dashboards, notification feeds, stock tickers, sports scores, progress indicators.
- LLM token streaming — rendering model output incrementally as it is generated, used by OpenAI, Anthropic, and Google for chat interfaces.
- HTTP infrastructure compatibility matters more than bidirectional throughput, especially in corporate networks with restrictive proxies.
- Automatic reconnection and stream resumption are needed without writing custom reconnection logic.

## Leave it out when
- Bidirectional real-time communication — chat applications, multiplayer games, collaborative editing require WebSockets or WebTransport.
- Binary data streaming — audio, video, or file transfer where Base64 encoding overhead is unacceptable.
- High-frequency bidirectional messaging — trading platforms that need order submission and market data in the same channel.
- Environments with aggressive proxy buffering where guaranteed real-time delivery is critical and HTTPS or HTTP/2 cannot be enforced.

## Costs
- Unidirectional only — data flows exclusively from server to client, requiring separate HTTP requests for any client-to-server communication.
- Text-only payloads — SSE transmits UTF-8 text, so binary data must be Base64-encoded, increasing payload size by approximately 33 percent.
- HTTP/1.1 connection limits — browsers enforce a maximum of six concurrent SSE connections per domain under HTTP/1.1, and opening multiple tabs can exhaust this limit.
- Proxy buffering risk — intermediate proxies can buffer the chunked transfer-encoding response, delaying event delivery indefinitely until the buffer fills or the connection closes.

## Instead of it
- [WebSocket](websocket.md): Take that when the browser also sends many small messages, as in shared editing.
- [gRPC](grpc.md): Enable high-performance typed service-to-service communication via HTTP/2 and Protocol Buffers binary serialization with automatic polyglot code generation from .proto contract definitions.
- [Message Broker](message-broker.md): Route, persist, and deliver messages between decoupled producers and consumers through a centralized intermediary that handles queuing, topic-based fan-out, delivery guarantees, and backpressure.
- [WebRTC](webrtc.md): Enable direct peer-to-peer audio, video, and arbitrary data exchange between browsers using standardized APIs with built-in NAT traversal and encryption.
- [Webhooks](webhooks.md): Tell another organisation's system about an event by sending a signed HTTP request to a URL it registered, and retry until it confirms receipt.

## Special form of
- [Publish-Subscribe](publish-subscribe.md): Decouple event producers from consumers by routing messages through a broker that fans out each published message to all interested subscribers asynchronously.

## Often used together in the pages
[Outbox Pattern](outbox.md), [Load Balancing](load-balancing.md), [Service Layer](service-layer.md), [API Versioning](api-versioning.md), [Backend for Frontend](backend-for-frontend.md), [GraphQL](graphql.md)
