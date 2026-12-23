# API Versioning

Manage breaking changes in an API contract by introducing explicit version identifiers so that existing consumers continue to function while new consumers adopt updated representations and behaviors.

Also called: API Version Management, REST API Versioning, Contract Versioning, API Lifecycle Management

## Seen in these pages
- [Choose an API style: REST, GraphQL, gRPC or messages](../choose-an-api-style.md): Keeps old clients working while the API changes.
- [Structure a mobile app: modules, state, offline data and shared code](../structure-a-mobile-app.md): Keeps old app versions working while the server changes.
- [Change a public API without breaking the programs that use it](../change-a-public-api-without-breaking-clients.md): Lets a client say which form it expects, by a version in the address or by an option that is off by default. A client that says nothing keeps the old form.
- [Let other people extend your product without breaking it](../extend-a-product-with-plugins.md): Lets a plugin state which host versions it supports. The host checks this before starting any plugin code.
- [Keep a growing HTTP API consistent](../keep-an-api-consistent.md): Keeps the old form for existing clients when an endpoint has to change to follow the rules.
- [Remove code, jobs, endpoints and columns that look unused](../remove-code-that-looks-unused.md): For outside callers, announces the removal and gives a date and a replacement.
- [Keep an application usable without a connection and send the changes later](../work-offline-and-sync-later.md): Lets the server still accept changes from an application that was offline or not updated for weeks.

## Problem
APIs evolve as business requirements change — fields are renamed, removed, or restructured, relationships between resources shift, and response envelopes change shape. Without a versioning strategy, any structural modification becomes a breaking change that simultaneously disrupts all consumers.

## How it works
Introduce an explicit version identifier into the API contract so that provider and consumers agree on which representation of a resource is in play. Four primary strategies exist — URI path versioning (/api/v2/orders), query parameter versioning (?version=2), custom header versioning (X-API-Version: 2), and media type versioning (Accept: application/vnd.company.v2+json). Each carries different trade-offs in discoverability, cache friendliness, and RESTful purity.

## Fits when
- Public APIs with external third-party consumers who cannot coordinate releases
- Platform APIs consumed by multiple teams on independent release cycles
- APIs where backward-incompatible schema changes are expected over the product lifecycle
- Microservice APIs consumed by other internal teams with different deployment cadences

## Leave it out when
- Internal-only APIs with a single consumer and coordinated releases
- APIs in early rapid prototyping where no stable consumers exist yet
- Event-driven message schemas where a schema registry handles compatibility
- GraphQL APIs where additive field evolution and field deprecation replace versioning

## Costs
- Multiple concurrent versions multiply testing, documentation, and code maintenance
- Technical debt accumulates as transformation layers grow between versions
- Risk of version sprawl if deprecation policy is not enforced with sunset deadlines
- Performance cost of version negotiation and response transformation under load

## Instead of it
- [Expand-Contract Migration](expand-contract-migration.md): You control all clients, so old and new shape only overlap for a short time.
- [Consumer-Driven Contract Testing](consumer-driven-contract-testing.md): You know the consumers and they can run tests with you.
- [Semantic Versioning](semantic-versioning.md): Give each release of a library a number in three parts that tells users whether an update may break their code.

## Often used together in the pages
[OpenAPI Contract](openapi-contract.md), [Outbox Pattern](outbox.md), [REST](rest.md), [Offline-First Architecture](offline-first.md), [Idempotent Operations](idempotent-operations.md), [Expand-Contract Migration](expand-contract-migration.md)
