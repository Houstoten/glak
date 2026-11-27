# Modular Monolith

Organize a single-deployment-unit application into loosely coupled, domain-oriented modules with enforced boundaries and stable facade APIs.

Also called: Modular Component Architecture, Domain-Oriented Monolith, Structured Monolith

## Problem
As monolithic applications grow, code for each business capability scatters across technical layers, making changes slow and risky. Developers take shortcuts under deadline pressure, allowing coupling to seep across domain boundaries that lack physical enforcement.

## How it works
Structure the codebase around DDD subdomains or bounded contexts rather than technical layers. Each module contains all its technical layers vertically and encapsulates implementation details behind a coarse-grained facade API that accepts and returns DTOs rather than domain entities. Modules communicate through well-defined interfaces, either synchronous method calls for simple cases or an in-process event bus for loosely coupled collaboration. Each module ideally owns its own database schema within a shared database, and no module accesses another modules tables directly.

## Fits when
- Monolith has outgrown a single teams cognitive capacity and changes are becoming slow and risky
- Business domain has identifiable bounded contexts that can serve as module boundaries
- Two or more teams need to work on the same application with minimal cross-team coordination
- Greenfield project where the domain is not yet fully understood and boundaries need discovery before physical separation

## Leave it out when
- Simple CRUD application with minimal domain logic where modular boundaries add unnecessary ceremony
- Specific components have dramatically different throughput requirements demanding independent scaling
- Different domains genuinely require different languages or runtimes for optimal implementation
- Regulatory compliance mandates physical process and data isolation between domains

## Costs
- All modules scale together as one unit, so a module handling disproportionate load cannot scale independently
- All modules must use the same language, runtime, and framework with no polyglot flexibility
- A memory leak or crash in one module takes down the entire application with no blast-radius isolation
- Without physical enforcement developers can bypass module boundaries through reflection, shared utilities, or direct database queries
