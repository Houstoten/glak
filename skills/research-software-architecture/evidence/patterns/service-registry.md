# Service Registry

Maintain a centralized database of service instance network locations so that clients and routers can discover healthy endpoints at runtime without hard-coded addresses.

Also called: Service Discovery Registry, Service Catalog, Service Directory

## Seen in these pages
- [Elect one leader among several servers](../elect-one-leader.md): Publishes the address and term of the current leader to clients.
- [Restart without dropping requests](../restart-without-dropping-requests.md): Removes the instance from discovery when there is no load balancer that polls readiness.

## Problem
In distributed and microservices architectures, service instances are ephemeral: they run on dynamically assigned hosts and ports, scale up and down via autoscaling groups, and may be deployed across multiple availability zones or data centers.

## How it works
Implement a dedicated registry service — a replicated database containing service instance records keyed by logical service name. Each record stores the instance's network location (IP address, port), health status, and optional metadata (version, environment, weight). On startup, each service instance registers its network location with the registry via self-registration or third-party registration. The registry periodically validates instance availability through health-check APIs or heartbeat renewals, marking or removing instances that fail checks.

## Fits when
- Microservices architectures with multiple independently deployed services whose instance counts change dynamically
- Systems using container orchestration or cloud auto-scaling where instances receive ephemeral IP addresses
- Polyglot environments where services written in different languages need to discover each other
- Multi-datacenter or multi-region deployments requiring cross-cluster service location

## Leave it out when
- Monolithic applications where a single deployment unit does not need dynamic service discovery
- Static low-change environments where services run on fixed well-known hosts that rarely change
- Systems with fewer than five services where direct configuration or environment variables suffice
- Kubernetes-native workloads exclusively where built-in Service resources and kube-proxy provide discovery

## Costs
- Adds operational overhead for setup, configuration, monitoring, and management of the registry cluster
- Creates a single point of failure risk if the registry is not deployed as a highly available cluster
- Requires the registry itself to use fixed well-known network addresses creating a bootstrapping challenge
- Forces a consistency-availability tradeoff — CP registries may become unavailable during partitions while AP registries may serve stale data

## Needs
- [Health Check](health-check.md): Dead addresses must disappear from the list.

## Often used together in the pages
[Timeout](timeout.md), [Graceful Shutdown](graceful-shutdown.md), [Health Check](health-check.md), [Idempotent Operations](idempotent-operations.md), [Fencing Token](fencing-token.md), [Heartbeat and Lease](heartbeat-lease.md)
