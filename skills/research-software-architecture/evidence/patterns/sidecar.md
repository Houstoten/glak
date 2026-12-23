# Sidecar

Deploy auxiliary components as co-located but process-isolated containers alongside the primary application to encapsulate cross-cutting concerns with language independence and shared lifecycle.

Also called: Sidecar Pattern, Sidekick Pattern, Sidecar Container

## Problem
Applications and services frequently require peripheral functionality such as monitoring, logging, configuration management, networking, security enforcement, service discovery, and health checks.

## How it works
Deploy a cohesive set of auxiliary tasks alongside the primary application in a separate process or container that shares the same host, pod, or virtual machine. The sidecar is co-located with the primary application but runs independently — it has its own process boundary, can be written in a different language, and can be updated separately. The sidecar and application share the same execution environment (network namespace, filesystem mounts, hostname) but are process- isolated. Each application instance gets its own sidecar instance; the sidecar cannot exist without its parent.

## Fits when
- Polyglot environments where the primary application uses diverse languages and the sidecar provides a consistent cross-cutting interface
- Cross-cutting concerns at scale — logging, monitoring, configuration, service discovery, or security must be uniform across many heterogeneous services
- Separate team ownership — a platform team owns the sidecar while application teams own the business logic
- Legacy application augmentation — extending legacy applications with HTTPS termination, metrics export, or circuit breaking without source code modification

## Leave it out when
- Synchronous critical-path operations where the added IPC latency from localhost communication is unacceptable for user response times
- Small or simple applications where the resource cost of deploying a sidecar per instance outweighs isolation benefits
- Independent scaling required — if the auxiliary component must scale at a different rate than the primary application, deploy it as a separate service
- Monolithic architectures without service decomposition that do not benefit from sidecar isolation

## Costs
- Resource overhead — every application instance gets its own sidecar instance, multiplying memory and CPU consumption across the fleet
- IPC latency vs. in-process — loopback interface communication increases latency compared to in-process library calls through memory
- Operational complexity — orchestrating deployment, configuration, health checks, and lifecycle of multiple containers per pod increases DevOps burden
- Debugging difficulty — distributed tracing across application and sidecar processes is harder than debugging a single process, especially cross-language

## Instead of it
- [Middleware](middleware.md): Take a library inside the application when all services use one language and you want fewer processes to run.

## Special form of
- [Proxy](proxy.md): Provide a surrogate or placeholder for another object to control access, manage lifecycle, or add cross-cutting behavior without altering the real subject's interface or implementation.

## Does not go with
- [Modular Monolith](modular-monolith.md): Organize a single-deployment-unit application into loosely coupled, domain-oriented modules with enforced boundaries and stable facade APIs.
