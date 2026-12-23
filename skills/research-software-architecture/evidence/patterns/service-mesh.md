# Service Mesh

Deploy coordinated sidecar proxies alongside microservices to handle discovery, load balancing, mTLS, observability, and resiliency as a shared infrastructure layer.

Also called: Service Mesh Pattern, Infrastructure Mesh, Sidecar Mesh

## Problem
When organizations decompose monoliths into microservices, each service must independently handle service discovery, load balancing, failure recovery, metrics collection, distributed tracing, and mutual authentication. Embedding this logic in application code creates three compounding problems.

## How it works
Deploy a lightweight network proxy as a sidecar alongside each service instance. All inbound and outbound traffic flows through this proxy, which handles service discovery, load balancing, retry logic, circuit breaking, mutual TLS, metrics collection, and distributed tracing transparently. The proxies form an interconnected mesh known as the data plane, coordinated by a centralized control plane that distributes configuration, routing rules, and security policies. Application code communicates only with its local proxy on localhost, unaware of the mesh infrastructure.

## Fits when
- Microservices architectures with tens to hundreds of services communicating synchronously via HTTP or gRPC
- Organizations requiring polyglot platform support where shared libraries would force language lock-in
- Systems needing zero-trust security with automatic mutual TLS between all services
- Environments requiring consistent observability across all services without application-level instrumentation

## Leave it out when
- Monolithic or simple multi-tier architectures with minimal inter-service communication
- Small service counts with fewer than ten services where the overhead outweighs the benefits
- Simple HTTP or DNS-based service discovery is sufficient for the topology
- Ultra-low-latency applications where additional proxy hops are unacceptable

## Costs
- Every request traverses an additional network hop through the sidecar proxy, adding measurable latency that may be unacceptable for ultra-low-latency workloads
- Each service instance gets a co-deployed proxy container, effectively doubling container count and consuming additional CPU and memory
- The mesh itself requires configuration, monitoring, upgrading, and high availability management, adding a significant new infrastructure dependency
- Teams must understand mesh concepts, proxy configuration, control plane APIs, and debugging through proxy-mediated communication

## Instead of it
- [API Gateway](api-gateway.md): Take a gateway when only traffic from outside needs login, limits and routing, and calls between services are few.
- [Event-Driven Architecture](event-driven-architecture.md): Decouple system components by routing all inter-service communication through asynchronous events, enabling independent scaling, fault isolation, and real-time responsiveness.

## Needs
- [Microservices](microservices.md): Structure an application as a collection of small, autonomous services organized around business capabilities, each independently deployable, scalable, and owned by a cross-functional team.

## Special form of
- [Sidecar](sidecar.md): Deploy auxiliary components as co-located but process-isolated containers alongside the primary application to encapsulate cross-cutting concerns with language independence and shared lifecycle.

## Does not go with
- [Serverless](serverless.md): Delegate infrastructure management to cloud providers, running business logic in ephemeral event-triggered functions and managed services to eliminate server provisioning.
