# Consumer-Driven Contract Testing

Let each consumer of an API record what it really uses, and let the provider check every version against these records before it is deployed.

Also called: Consumer-Driven Contracts, CDC Testing, Pact Testing

## Seen in these pages
- [Choose a mix of unit, integration and end-to-end tests, and keep it stable and fast](../choose-a-mix-of-tests.md): Checks the agreement between two services without starting both in one end-to-end test.
- [Change a public API without breaking the programs that use it](../change-a-public-api-without-breaking-clients.md): Lets known clients state the requests and fields they rely on, and checks them against each server change. It cannot cover clients you do not know.
- [Test code that needs a database or an outside service](../test-code-that-needs-a-database-or-service.md): When another team in your company owns the service, checks your expectations against their code. It rarely works with a public provider.
- [Keep an outside API from leaking into the code](../wrap-a-third-party-api.md): Checks that your idea of the API still matches the real one. For an outside provider, this is usually your own test against its test system.

## Problem
The orders team renames a field that looks unused. Its own tests pass. After the deployment the invoice service fails, because it read that field, and nobody on the orders team knew. The invoice service had tests too, but they ran against a hand-written fake that still returned the old name.

## How it works
Split one integration test into two halves that share a file. In the consumer's test, its real client code calls a mock server. The test states each request and the smallest answer that the client needs. When it passes, the tool writes these pairs to a contract file. The provider's build takes the contracts, sends each recorded request to the real provider, started with prepared data, and compares the answer. Extra fields are allowed, a missing field or another type is an error.

## Fits when
- You control both sides, or both teams have agreed to do this, and they deploy at different times
- One provider has a limited number of known consumers
- Messages in a queue need the same protection; the contract then describes the message instead of a request

## Leave it out when
- The consumers are unknown, as with a public API; publish a schema and compare each new version with the last one
- Consumer and provider are built and deployed together from one commit; a normal integration test is enough
- The provider only passes the request on without checking it; make the contract with the service behind it
- You want to test load, permissions or business rules

## Costs
- The broker, the pipeline steps and the provider's test data must be maintained
- The contract covers the form of messages. Whether the provider calculates correctly needs its own tests
- A consumer without a contract is invisible, and the provider can still break it

## Instead of it
- [API Versioning](api-versioning.md): Consumers are unknown or outside your control.
- [End-to-End Testing](end-to-end-testing.md): Drive the running application the way a user does, usually in a real browser, to check that the most important journeys work through all parts together.

## Often used together in the pages
[Adapter](adapter.md), [Dependency Injection](dependency-injection.md), [Architecture Fitness Function](architecture-fitness-function.md), [Integration Testing](integration-testing.md), [End-to-End Testing](end-to-end-testing.md), [Test-Driven Development](test-driven-development.md)
