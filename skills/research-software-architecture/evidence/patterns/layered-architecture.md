# Layered Architecture

Organize application components into horizontal layers with strict downward dependencies, isolating presentation, business logic, and data access concerns.

Also called: Horizontal Layering

## Problem
As applications grow in complexity, entangling user interface logic, business rules, and data access into a single undifferentiated codebase creates cascading change propagation, where modifications in one concern ripple unpredictably into others. Testing requires standing up the entire stack because no single concern can be exercised in isolation.

## How it works
Introduce horizontal separation by grouping related functionality into distinct layers with well-defined interfaces between them. Each layer encapsulates a specific technical concern. The Presentation Layer handles user interaction, HTTP request routing, and response rendering. The Business or Domain Layer implements business rules, validations, calculations, and workflows. The Persistence or Data Access Layer manages data retrieval and storage operations, query construction, and ORM mappings. The Database Layer provides the actual data store.

## Fits when
- Starting a new project when the optimal architecture is not yet known and a safe default is needed
- Small-to-medium business applications and websites with stable, well-understood requirements
- Applications where the team is organized by technical specialty (frontend, backend, DBA)
- Migrating on-premises applications to the cloud with minimal rearchitecting

## Leave it out when
- High-performance, low-latency systems that cannot tolerate layer traversal overhead
- Systems requiring fine-grained independent scaling of individual components
- Applications requiring continuous deployment and independent release cycles for features
- Large, complex domains better served by domain-driven decomposition with bounded contexts

## Costs
- Even small changes may require redeploying the entire monolithic application
- Requests passing through layers with no meaningful processing waste resources (sinkhole anti-pattern)
- Tightly coupled monolithic deployment makes fine-grained independent scaling expensive
- Each request traverses multiple layers adding latency even when intermediate layers perform no processing
