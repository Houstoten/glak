# OpenAPI Contract

Describe an HTTP API in one machine-readable file, and use that file for documentation, generated clients and checks of every change.

Also called: OpenAPI Specification, Swagger File, API Description, Contract-First API, Design-First API, Generated API Client

## Seen in these pages
- [Choose an API style: REST, GraphQL, gRPC or messages](../choose-an-api-style.md): The written description that a REST API needs, as the one source for client types and a check for breaking changes.
- [Structure a mobile app: modules, state, offline data and shared code](../structure-a-mobile-app.md): In the Immich example, a build check stops API changes that would break installed apps.
- [Change a public API without breaking the programs that use it](../change-a-public-api-without-breaking-clients.md): In the Zulip example, real responses are checked against the API description.
- [Keep a growing HTTP API consistent](../keep-an-api-consistent.md): Describes the API in a file that programs can read, compare and use to make client code.

## In a real project: immich-app/immich
Self-hosted photo server with a web app, a mobile app and other API clients.

- What it does: The description file and the clients are generated and checked in. The build fails if they are old, and compares the file with the main branch to find breaking changes.
- Limits: The comparison is with the main branch, not with the versions that people still run. A separate check covers new required fields that older servers do not send to the mobile app.
- A tool compares the changed file with the one on the main branch and fails on errors. https://github.com/immich-app/immich/blob/bd79aa9afde9/.github/workflows/check-openapi.yml#L30-L36
- The build stops when the checked-in file or client differs from the generated one. https://github.com/immich-app/immich/blob/bd79aa9afde9/.github/workflows/test.yml#L1012-L1019
- 2026-02-18 (pull request, merged): "This is a good addition as we recently introduced a breaking change to the spec in v2.5.4" A break reached a release and an outside client had to react. The check was added after that. https://github.com/immich-app/immich/pull/26223

## In a real project: moby/moby
The open-source project behind Docker Engine.

- What it does: People edit the OpenAPI file by hand. Documentation, an older format for existing tools and some Go types are generated from it.
- Limits: Most shared Go types are still written by hand, so the file does not control all of the code.
- One file is edited, and the Swagger file is generated for older tools. https://github.com/moby/moby/blob/4a555486e7a7/api/README.md#L48-L51
- 2026-10-29 (pull request, merged): "Swagger 2.0 cannot express media types per response" The old format could not describe the API exactly. A generated copy keeps the older tools working. https://github.com/moby/moby/pull/53630

## Problem
An HTTP API has no built-in description. Documentation, server code and hand-written client types are three copies of the same facts, and they drift apart. A renamed field passes all tests of the server and breaks an app that is already installed. Each new client team asks the same questions about fields and errors.

## How it works
Keep one OpenAPI file (YAML or JSON) that lists each path, its parameters, request and response bodies, error answers and login method. Choose one source of truth. In design-first, people edit the file and discuss it before the code. In code-first, the framework produces the file from routes and types, for example FastAPI or NestJS. Both work if the other side is generated or checked and never edited by hand. Keep the file in version control.

## Fits when
- An HTTP API has clients in another language, another team or another company
- Installed apps or partners cannot update at the same time as the server

## Leave it out when
- One team owns the server and its only client in the same language and repository; share the types directly
- Clients choose their own fields; use graphql, which has its own schema
- Internal calls need speed or streams; grpc has its contract in .proto files

## Costs
- Generators and their templates must be maintained, and generated code is often not pretty
- Some behaviour, such as streams or rules between fields, is hard to describe

## Instead of it
- [GraphQL](graphql.md): Take it when many different screens choose their own fields. Its schema is part of the protocol.
- [gRPC](grpc.md): Take it for calls between your own services, where the .proto file is the contract.

## Often used together in the pages
[API Versioning](api-versioning.md), [REST](rest.md), [Architecture Fitness Function](architecture-fitness-function.md), [Problem Details](problem-details.md), [Load Balancing](load-balancing.md), [Service Layer](service-layer.md)
