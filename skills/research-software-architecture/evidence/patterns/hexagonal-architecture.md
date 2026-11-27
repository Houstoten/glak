# Hexagonal Architecture

Isolate core logic from infrastructure by defining technology-agnostic ports and pluggable adapters, enabling the system to be driven equally by users, tests, APIs, or batch scripts.

Also called: Ports and Adapters, Ports & Adapters, Hexagonal Pattern

## Problem
Traditional layered architectures allow business logic to leak into UI controllers, stored procedures, and data-access code, creating tight coupling between domain rules and infrastructure.

## How it works
Define an explicit boundary — the hexagon — around the application's domain logic. External actors interact through ports (purpose-oriented interfaces) via adapters (technology-specific translators). Driving ports (primary) expose what the application can do and are invoked by driving actors such as REST controllers, CLI commands, or test harnesses. Driven ports (secondary) declare what the application needs from the outside world and are implemented by driven adapters such as database repositories, message brokers, or email services.

## Fits when
- Complex domain logic requiring isolation from infrastructure concerns
- Multiple client types consuming the same domain (REST, CLI, events, tests)
- Projects where database or UI technology is expected to change over the lifecycle
- Long-lived systems where adaptability outweighs initial setup cost

## Leave it out when
- Simple CRUD applications with minimal business rules
- Prototypes or proof-of-concept implementations with throwaway code
- Latency-critical paths where adapter indirection adds unacceptable overhead
- Very small teams with tight deadlines and no expectation of technology change

## Costs
- Increased structural complexity with multiple modules, ports, and adapters
- Mapping overhead between adapter data formats and domain objects
- Steeper learning curve for teams unfamiliar with dependency inversion
- Boilerplate adapter code for straightforward CRUD operations
