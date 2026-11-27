# Bounded Context

Define explicit boundaries around cohesive subdomains so each context owns its ubiquitous language, domain model, and data schema, enabling autonomous evolution and clear integration contracts.

Also called: DDD Bounded Context, Linguistic Boundary, Model Boundary

## Problem
Large software systems that attempt a single unified domain model suffer from polysemy — the same terms meaning different things across departments — model bloat as the schema tries to satisfy every stakeholder, team coupling when multiple groups modify the same model, ambiguous ownership with no clear responsibility for consistency, and leaky abstractions when external system schemas contaminate the internal domain.

## How it works
Explicitly define boundaries around cohesive subdomains. Within each bounded context, establish a ubiquitous language — a shared vocabulary created by developers and domain experts together — and a self-contained domain model comprising entities, value objects, and aggregates. Each context owns its own data schema and is maintained by a dedicated team aligned via Conway's Law.

## Fits when
- System has multiple subdomains with distinct vocabularies and business rules
- Multiple teams work on the same codebase and step on each other's changes
- The same term (e.g., Customer, Account, Order) means different things in different parts of the system
- Migrating a monolith to microservices and need principled decomposition boundaries

## Leave it out when
- Small application with a single cohesive domain and one development team
- Domain is simple enough that a single model serves all stakeholders without ambiguity
- Team lacks access to domain experts for collaborative language definition
- Startup prototyping phase where boundaries are unknown and will shift rapidly

## Costs
- Defining correct boundaries requires deep domain knowledge and iterative refinement
- Cross-context communication adds latency and requires translation or mapping logic
- Data duplication across contexts increases storage costs and synchronization complexity
- Refactoring boundaries after initial decomposition is expensive and risky
