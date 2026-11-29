# gRPC

Enable high-performance typed service-to-service communication via HTTP/2 and Protocol Buffers binary serialization with automatic polyglot code generation from .proto contract definitions.

Also called: Google Remote Procedure Call, gRPC Remote Procedure Call, Protocol Buffers RPC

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
