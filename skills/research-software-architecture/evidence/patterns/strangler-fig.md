# Strangler Fig

Incrementally migrate a legacy system by introducing a routing facade that progressively shifts traffic from old components to new services, enabling continuous operation and reducing migration risk.

Also called: Strangler Fig Pattern, Strangler Application, Incremental Migration Pattern

## Problem
Legacy monolithic systems accumulate technical debt as their development tools, hosting technology, and underlying architectures become obsolete. Adding new features compounds complexity, making the system progressively harder to maintain, extend, and scale.

## How it works
Introduce a routing facade (proxy) between clients and the backend system. The facade intercepts all incoming requests and routes them either to the legacy application or to newly built replacement services. Initially the facade routes all traffic to the legacy system. As the team extracts functionality piece by piece into new services, the facade progressively shifts traffic to the new implementations. An anti-corruption layer translates between legacy and modern interfaces where their contracts diverge, preventing legacy data models from contaminating new service boundaries.

## Fits when
- Migrating large monolithic applications to microservices or modular architecture
- Legacy system must remain operational during an extended multi-phase migration effort
- Big-bang rewrite is too risky due to system size, complexity, or regulatory constraints
- Business requires ongoing feature development while migration proceeds in parallel

## Leave it out when
- Requests to the backend system cannot be intercepted by a proxy or routing layer
- System is small enough that complete replacement is straightforward and low-risk
- Organization needs to fully decommission the legacy system on a hard deadline
- Legacy system is so outdated that modification for proxy integration is impractical

## Costs
- Requires building transitional architecture (facade, anti-corruption layer) that is eventually discarded
- May require modifying the legacy application to decouple services and support proxy interception
- Facade can become a single point of failure or a performance bottleneck if not properly managed
- Data synchronization between legacy and new data stores adds operational complexity
