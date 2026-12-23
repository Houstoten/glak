# Monolith

Build and release the whole application as one unit, so that parts call each other directly and usually share one database.

Also called: Monolithic Architecture, Monolithic Application, Single Application, Single Deployable Unit, All-in-one Application, Majestic Monolith

## Seen in these pages
- [Split a service into several, or keep one with clear parts](../split-or-keep-one-service.md): The choice to keep one service. The page adds clear parts inside it.

## In a real project: immich-app/immich
Immich, a photo server that people host themselves.

- What it does: One server image holds the web API and the background work, such as making thumbnails and converting videos. It used to run as two containers. Since 2024 one container starts both parts, with one PostgreSQL database.
- Limits: It is not one single process. The API and the background work are separate workers inside the container, and machine learning is a separate container in Python.
- The one program starts every enabled worker. https://github.com/immich-app/immich/blob/bd79aa9afde9/server/src/main.ts#L21-L35
- The parts that are deployed. An older sentence higher on the same page still describes two server containers. https://github.com/immich-app/immich/blob/bd79aa9afde9/docs/docs/developer/architecture.mdx#L51-L56
- 2024-05-14 (pull request, merged): "POC for bringing microservices into the server instance by using Node.JS worker threads." The change that joined the two parts was merged. The text gives no reason. Fewer containers to install is our own guess. https://github.com/immich-app/immich/pull/9426

## Problem
A product needs many functions, such as accounts, orders and reports. Each function could be its own service, but then calls cross the network, data is spread over several stores, and the team must deploy and watch many programs. A small team, or a product whose shape still changes every month, pays that cost and gets little back.

## How it works
Keep all functions in one codebase and build one artifact from it, such as a container image. Parts talk through function calls. A change that touches several parts is one commit, one release and one database transaction. To handle more load, run more copies of the same program behind a load balancer. For slow work, start the same artifact a second time as a background worker. Outside systems such as a database, a cache or a payment provider are still separate. A monolith says how the software is released, not how good the code is inside.

## Fits when
- A new product, or one to a few teams that can release together
- Many actions change data of several parts at once
- Customers install the software themselves and need few moving parts

## Leave it out when
- The need is one script, one form or a content site; use a small script, a hosted tool or static-site-generation first
- Several teams already block each other's releases, and clear modules and a faster pipeline did not help; consider microservices
- One part needs other hardware or stricter access than the rest; move out only that part

## Costs
- A crash or memory leak in one part can stop all parts
- Builds, tests and releases get slower as the code and the number of teams grow
- One main technology stack, and a large upgrade affects everything

## Instead of it
- [Microservices](microservices.md): Take separate services when several teams must release alone, or when parts need very different machines or access.
- [Service-Oriented Architecture](service-oriented-architecture.md): Take it when several separate applications need the same business function.
- [Serverless](serverless.md): Delegate infrastructure management to cloud providers, running business logic in ephemeral event-triggered functions and managed services to eliminate server provisioning.

## Often used together in the pages
[Bounded Context](bounded-context.md), [Database per Service](database-per-service.md), [Microservices](microservices.md), [Modular Monolith](modular-monolith.md), [Horizontal Scaling](horizontal-scaling.md), [Strangler Fig](strangler-fig.md)
