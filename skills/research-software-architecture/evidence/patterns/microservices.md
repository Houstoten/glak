# Microservices

Structure an application as a collection of small, autonomous services organized around business capabilities, each independently deployable, scalable, and owned by a cross-functional team.

Also called: Microservice Architecture, Microservices Architecture Style, Fine-Grained SOA

## Seen in these pages
- [Split a service into several, or keep one with clear parts](../split-or-keep-one-service.md): The choice to split into services that are deployed separately.

## Problem
As monolithic applications grow in size and organizational scope, they encounter compounding problems that reduce agility. The entire codebase must be redeployed for any change, slowing release velocity and blocking unrelated features behind a single release train.

## How it works
Decompose the application into a set of loosely coupled services, each implementing a single business capability within a bounded context. Each service owns its data store (polyglot persistence), is developed by a small cross-functional team, and deploys through its own CI/CD pipeline. Services communicate through well-defined APIs using either synchronous protocols (REST, gRPC) or asynchronous messaging (event buses, message queues).

## Fits when
- Large, complex applications where monolithic modularity is insufficient to contain coupling across team boundaries
- Organizations requiring rapid, frequent, independent deployment of different business capabilities
- Systems where different components have vastly different scaling requirements
- Multiple autonomous teams working in parallel on the same product

## Leave it out when
- Simple applications where the microservices premium outweighs the benefits
- Greenfield projects where service boundaries are not yet understood; start with a monolith and extract services as boundaries emerge
- Teams lacking distributed systems expertise, DevOps maturity, or operational tooling
- Systems requiring strong ACID consistency across multiple data domains

## Costs
- Distributed systems complexity introduces remote call latency, partial failure modes, and harder debugging than in-process communication
- Eventual consistency replaces ACID transactions across services, requiring sagas, compensating transactions, and careful consistency management
- Operational overhead demands mature DevOps practices, automated deployment pipelines, container orchestration, centralized logging, and distributed tracing
- Network latency accumulates across long call chains and chatty APIs, degrading end-to-end response times

## Instead of it
- [Layered Architecture](layered-architecture.md): Organize application components into horizontal layers with strict downward dependencies, isolating presentation, business logic, and data access concerns.
- [Modular Monolith](modular-monolith.md): Organize a single-deployment-unit application into loosely coupled, domain-oriented modules with enforced boundaries and stable facade APIs.
- [Monolith](monolith.md): Build and release the whole application as one unit, so that parts call each other directly and usually share one database.
- [N-Tier Architecture](n-tier-architecture.md): Run the user interface, the business logic and the data store as separate parts on the network, so that each can be scaled and protected on its own.
- [Service-Oriented Architecture](service-oriented-architecture.md): Build a system from a few larger services, each with a published interface, so that several applications can use the same business function.

## Needs
- [API Gateway](api-gateway.md): Provide a unified entry point that routes, aggregates, and secures client requests to backend microservices, decoupling consumers from internal service topology and protocol details.
- [Service Registry](service-registry.md): Maintain a centralized database of service instance network locations so that clients and routers can discover healthy endpoints at runtime without hard-coded addresses.

## Does not go with
- [Unit of Work](unit-of-work.md): Track all objects modified during a business transaction, coordinate persisting those changes as a single atomic operation, and detect concurrency conflicts from simultaneous writes.
- [Singleton](singleton.md): Ensure a class produces exactly one instance throughout the application lifetime and provide a globally accessible entry point with lazy initialization.

## Often used together in the pages
[Bounded Context](bounded-context.md), [Database per Service](database-per-service.md), [Modular Monolith](modular-monolith.md), [Monolith](monolith.md), [Horizontal Scaling](horizontal-scaling.md), [Strangler Fig](strangler-fig.md)
