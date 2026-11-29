# GraphQL

Expose a strongly-typed, single-endpoint API that lets clients declaratively request exactly the data they need, eliminating over-fetching and under-fetching across diverse consumers.

Also called: GraphQL API, GraphQL Query Language, Schema-First API

## Problem
Traditional REST APIs expose fixed data structures through multiple endpoints, each returning a predetermined set of fields.

## How it works
Introduce a schema-first, single-endpoint API layer using the GraphQL query language. The server defines a strongly-typed schema using the Schema Definition Language (SDL) that describes all available types, their fields, and relationships. Clients submit declarative queries specifying exactly which fields they need, and the server returns a response matching that exact shape. The execution engine uses resolver functions — one per field — to fetch data from underlying data sources such as databases, REST APIs, or microservices.

## Fits when
- Multiple client types (web, mobile, IoT) need different data shapes from the same backend
- Frontend teams need to iterate on data requirements without waiting for backend changes
- The application aggregates data from multiple backend services or data sources
- Bandwidth optimization matters in mobile or low-connectivity environments

## Leave it out when
- Simple CRUD applications with a single client type that maps cleanly to resources
- Third-party APIs where REST conventions (status codes, HTTP verbs, URL-based caching) are expected
- Systems requiring heavy HTTP-level caching without application-layer caching infrastructure
- Small teams without the capacity to maintain schema governance and resolver optimization

## Costs
- Schema design requires significant domain knowledge upfront and poor schema decisions are difficult to change later
- Single-endpoint POST model bypasses HTTP-level caching (browser, CDN, proxy), requiring application-layer cache solutions
- Naive resolver implementations trigger N+1 database queries, requiring DataLoader or batching patterns to mitigate
- Deeply nested or computationally expensive queries can overwhelm servers without query depth limiting and cost analysis
