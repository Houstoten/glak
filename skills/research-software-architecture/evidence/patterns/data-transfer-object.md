# Data Transfer Object

Carry data across process or network boundaries in a single coarse-grained container, reducing remote call overhead and decoupling internal domain models from external API contracts.

Also called: DTO, Transfer Object, Value Object (deprecated J2EE usage)

## Seen in these pages
- [Add types, a linter or strict checks to an old codebase step by step](../add-types-or-strict-checks-gradually.md): Gives data from requests, files and other services a named type, after the program has checked it. Without that check the type is only a promise.
- [Get data in a fixed form from a language model, and trust only what was checked](../get-reliable-structured-output-from-a-model.md): Keeps the answer in a small class of its own. It is turned into a real record only after the checks.
- [Keep a growing HTTP API consistent](../keep-an-api-consistent.md): Gives every request and answer a named type of its own, so that a change of a database column does not change the API by accident.
- [Check input and data from outside systems](../validate-input-at-the-edges.md): The typed input object. It describes the allowed shape and limits, and is separate from the database model, so a client cannot set internal fields.
- [Generate and deliver scheduled reports written by an LLM](../write-scheduled-reports-with-an-llm.md): Typed input and output for each stage, so that a stage can be tested and replaced alone.

## Problem
When clients interact with remote interfaces such as REST APIs, gRPC endpoints, or microservice boundaries, each call incurs significant network overhead from serialization, transmission latency, and connection management.

## How it works
Create a plain, serializable object that holds all the data needed for a particular interaction. The server populates this object through an assembler or mapper component that translates between domain objects and DTOs, then returns it in a single call. The DTO contains no business logic — only storage, retrieval, and serialization mechanisms. On the client side, the received DTO provides local access to all transferred data without additional remote calls. For updates, the client can modify the DTO and send it back, allowing the server to merge changes through a single coarse-grained method.

## Fits when
- Any scenario involving network boundaries where each call has latency cost, such as REST APIs, gRPC, GraphQL, or message queues
- Transferring data between microservices where stable contracts and hidden internal domain models are required
- Shaping query results into view-specific projections that differ from the write model in CQRS architectures
- When the client needs a subset or aggregation of data from multiple domain objects

## Leave it out when
- Between layers within the same process where no network boundary exists, as the mapping cost outweighs the benefits
- Simple CRUD applications where domain objects closely match the API shape and there is minimal business logic
- Speculative distribution scenarios where DTOs are added in case you want to distribute later rather than when a remote boundary actually exists
- When entity objects are already lightweight POJOs and passing them directly between co-located layers carries no security or coupling risk

## Costs
- Every DTO requires assembler or mapper code to translate to and from domain objects, which is tedious and error-prone
- Each use case or view may need its own DTO, leading to class proliferation that can bloat the codebase
- When multiple clients hold copies of a DTO, data can become stale and concurrent modifications require conflict detection
- Separating data from behavior can encourage an anemic domain model where business logic migrates away from where it belongs

## Instead of it
- [Active Record](active-record.md): Wrap a database table row in a domain object that combines data access and business logic, mapping each class to a table and each instance to a row.
- [GraphQL](graphql.md): Expose a strongly-typed, single-endpoint API that lets clients declaratively request exactly the data they need, eliminating over-fetching and under-fetching across diverse consumers.
- [Value Object](value-object.md): Model identity-less domain concepts as immutable objects whose equality is determined entirely by the values of their constituent properties, eliminating aliasing bugs and primitive obsession.

## Often used together in the pages
[Adapter](adapter.md), [Architecture Fitness Function](architecture-fitness-function.md), [Prompt Versioning](prompt-versioning.md), [Structured Output](structured-output.md), [Retry](retry.md), [Timeout](timeout.md)
