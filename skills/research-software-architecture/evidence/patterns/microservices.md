# Microservices

Structure an application as a collection of small, autonomous services organized around business capabilities, each independently deployable, scalable, and owned by a cross-functional team.

Also called: Microservice Architecture, Microservices Architecture Style, Fine-Grained SOA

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
