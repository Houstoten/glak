# Choose an API style: REST, GraphQL, gRPC or messages

Decide how clients or other services ask your system for data, give it commands, or hear about changes. Choose per group of clients, not once for the whole company.

## In short

**Usual way:** REST with JSON over HTTP is the usual default, and we are very sure of this. In a 2023 survey 86 percent used it, and Microsoft's guide also starts there. Many teams add webhooks or a queue for work that needs no answer. Consider GraphQL when several different clients need different parts of connected data, and gRPC when you control both sides and need speed or streams.

**Choices:**
- REST, meaning plain HTTP with one address per kind of data. Fits when: Clients are unknown or many, such as partners, scripts and customers. Reads should use normal HTTP caches. This is the option to beat when nothing below clearly applies.
- GraphQL, where the client sends a query that names the fields it wants. Fits when: Several different clients, such as web, mobile and partner apps, read connected data in different shapes, and a team can own the schema (the list of types and fields) for years.
- gRPC, where a shared file defines the calls and code is generated for both sides. Fits when: You control both sides, usually service to service, and want typed clients in several languages, many small calls, or streams of messages in both directions.
- Messages through a broker, a server that stores them and passes them on. Fits when: The sender does not need an answer. Several services react to something that happened, or the receiver may be slow or down.

**Traps:**
- **The same user gets the same permission decision through every API style and every path to an object.** Without a shared service-layer check, one route is protected and another is not. In GraphQL, a hidden object can be reached through a link from a visible one.
- **One request has a known upper limit for work.** Without cost limits, a short GraphQL query with nested lists, or many aliases of a slow field, can keep the database busy. Counting requests per minute does not stop it.
- **An event is sent if, and only if, the data change was saved.** Without an outbox, a crash between saving and sending loses the event, or a cancelled change is announced anyway.
- **Old clients keep working until you decide otherwise.** Without api-versioning rules, a removed field or reused message number breaks an app that you cannot update.

**Try first:** Run one table of users and objects, including an anonymous user and another customer, against each API style and each path to the object. Expect: The decisions are the same everywhere. An unknown route is refused.

**Sources:**
- InfoWorld report on the 2023 Postman State of the API survey: "REST remains the most-used API architecture, with 86% using it." https://www.infoworld.com/article/3700656/ai-is-catching-on-with-api-developers.html
- Matt Bessey, a developer who ran GraphQL in production for several years, 2024: Outside users could write any query, so each field needed its own permission check, and each query needed a cost limit. One kind of invalid query used 2,000 times more memory than its own text. He now prefers JSON over REST with an OpenAPI description. https://bessey.dev/blog/2024/05/24/why-im-over-graphql/
- mattermost/mattermost: REST. It added GraphQL beside it to reduce requests, then removed it. https://github.com/mattermost/mattermost/blob/2b8ad742a8e5/server/channels/api4/channel_category.go#L30-L48
- saleor/saleor: GraphQL only, with several limits for each request. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/graphql/views.py#L490-L512
- usememos/memos: One set of .proto files. The browser uses Connect, a gRPC variant that works in browsers, and other clients can use REST generated from the same files. https://github.com/usememos/memos/blob/b1a94e3808e4/proto/buf.gen.yaml#L10-L31

## Choices
- **REST, meaning plain HTTP with one address per kind of data.** Fits when: Clients are unknown or many, such as partners, scripts and customers. Reads should use normal HTTP caches. This is the option to beat when nothing below clearly applies. Costs: One screen may need many calls, or special endpoints and flags. Types and client code are not automatic. You must write and check a description of the API, such as an OpenAPI file.
- **GraphQL, where the client sends a query that names the fields it wants.** Fits when: Several different clients, such as web, mobile and partner apps, read connected data in different shapes, and a team can own the schema (the list of types and fields) for years. Costs: Any client can write an expensive query, so you need cost limits. Permissions must hold on every path to an object. Lists of linked objects need batched loading. Queries are normally sent as POST, so shared HTTP caches do not help without extra work. A failed query often still returns HTTP status 200, so monitoring must read the errors in the answer.
- **gRPC, where a shared file defines the calls and code is generated for both sides.** Fits when: You control both sides, usually service to service, and want typed clients in several languages, many small calls, or streams of messages in both directions. Costs: A browser cannot make plain gRPC calls. It needs a variant such as gRPC-Web or Connect, through a proxy or in the server. Messages are binary, so they are harder to inspect. Every caller needs the generated code. Connections stay open for a long time, so a simple load balancer can send all calls to one server. Balance per call instead.
- **Messages through a broker, a server that stores them and passes them on.** Fits when: The sender does not need an answer. Several services react to something that happened, or the receiver may be slow or down. Costs: The other side is up to date only later. You run a broker and workers. Messages can arrive twice, late or out of order, and one can be lost if it is not saved together with the data change.
- **Two styles over one set of business functions.** Fits when: Two groups of clients really differ, for example your own web app and outside scripts. It works best when both are generated from one definition. Costs: Login, permissions, limits and errors must behave the same on both. Two styles written by hand mean every feature is built twice.

## What most teams do
REST with JSON over HTTP is the usual default, and we are very sure of this. In a 2023 survey 86 percent used it, and Microsoft's guide also starts there. Many teams add webhooks or a queue for work that needs no answer. Consider GraphQL when several different clients need different parts of connected data, and gRPC when you control both sides and need speed or streams.

**The examples below:** Mattermost follows the usual way after removing GraphQL. Saleor with GraphQL only and Memos with generated Connect and REST are less common, and Open edX uses messages because it runs many separate services.
- InfoWorld report on the 2023 Postman State of the API survey (survey): "REST remains the most-used API architecture, with 86% using it." The 2023 survey by the maker of an API tool; REST use fell slightly but stayed far ahead. https://www.infoworld.com/article/3700656/ai-is-catching-on-with-api-developers.html
- Azure Architecture Center, API design for microservices (official docs): "Use REST over HTTP unless you need the performance benefits of a binary protocol." Microsoft gives REST as the default even between services. https://learn.microsoft.com/en-us/azure/architecture/microservices/design/api-design

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **Matt Bessey, a developer who ran GraphQL in production for several years, 2024:** Outside users could write any query, so each field needed its own permission check, and each query needed a cost limit. One kind of invalid query used 2,000 times more memory than its own text. He now prefers JSON over REST with an OpenAPI description. "We would regularly find that our queries were spending more time authorising data than anything else." **For you:** If you control all clients, REST with a written description gives you types with less work. Before choosing GraphQL, plan permissions for each field and limits for each query. https://bessey.dev/blog/2024/05/24/why-im-over-graphql/
- **GitHub, a code hosting service with many outside developers, 2016:** The REST API caused over 60% of the requests to the database servers. Outside programs often needed two or three calls for one full view. A small team first built one feature, emoji reactions, with GraphQL and then opened the API to the public. "our responses simultaneously sent too much data and didn’t include data that consumers needed" **For you:** GraphQL fits when many unknown clients need different parts of connected data. Try it on one real feature first, as GitHub did. https://github.blog/2016-09-14-the-github-graphql-api/
- **Dropbox, a file storage company with hundreds of services in several languages, 2019:** Dropbox chose gRPC for calls between its own services, mainly because its messages were already described in protobuf. It put old and new calls behind one common interface, ran both servers at the same time, and moved one client after another. "Migration will likely take way more time than the development itself." **For you:** What you already have may decide more than a comparison of features. The reasons here are many services in many languages, so a team with one or two services does not need this. https://dropbox.tech/infrastructure/courier-dropbox-migration-to-grpc

## Patterns in it
- [REST](patterns/rest.md): Gives each kind of data an address and uses normal HTTP methods, status codes and caching.
- [GraphQL](patterns/graphql.md): Lets the client choose fields and linked objects from one schema.
- [gRPC](patterns/grpc.md): Defines calls and messages in one file and generates client and server code.
- [Message Broker](patterns/message-broker.md): Keeps messages until the receivers have handled them.
- [Service Layer](patterns/service-layer.md): Holds the business rules and permission checks once, below every API style.
- [Backend for Frontend](patterns/backend-for-frontend.md): Offers one combined call for a screen of one client. Often a smaller answer to "too many requests" than a new API style.
- [Request Batching](patterns/request-batching.md): Loads linked objects and checks permissions for many items at once.
- [Outbox Pattern](patterns/outbox.md): Saves a message in the same transaction as the data change, so that a crash does not lose it.
- [API Versioning](patterns/api-versioning.md): Keeps old clients working while the API changes.
- [Load Balancing](patterns/load-balancing.md): With gRPC, connections stay open for long, so calls must be balanced one by one, not per connection.
- [OpenAPI Contract](patterns/openapi-contract.md): The written description that a REST API needs, as the one source for client types and a check for breaking changes.
- [Server-Sent Events](patterns/server-sent-events.md): Advised for streams from server to browser. The Memos example uses it for live updates.

## Related pages
- [Put nothing, a proxy, an API gateway or a backend per frontend between clients and services](choose-an-api-gateway-or-a-backend-per-frontend.md)
- [Keep a growing HTTP API consistent](keep-an-api-consistent.md)
- [Let parts of one application call each other directly, or through events](direct-calls-or-events.md)
- [Keep a search index in step with the database without losing or reversing changes](keep-search-in-sync-with-the-database.md)

## How it fits together
Our summary, not evidence.
1. List the clients. For each one write down: who controls its releases, browser or server, public or internal, and whether it needs an answer now.
2. Measure the real problem first, such as the number and size of requests for the slowest screen. If one screen makes many calls, try one combined endpoint before a second API style.
3. Use messages only for facts that already happened. If the caller needs a result, use a call.
4. Put business rules and permission checks in functions that know nothing about HTTP, GraphQL or gRPC.
5. Keep one source for the types: an OpenAPI file, a GraphQL schema or .proto files. Generate clients from it, and let the build fail if generated code is old or a change breaks existing clients.
6. For GraphQL, before opening it to others: limit query cost, page size, aliases (the same field asked several times under other names) and operations per request. Load linked objects in batches. If all clients are yours, accept only a stored list of known queries.
7. Decide on caching. For REST, use ETag (a version mark that lets the server answer "not changed") or a time limit. Never let a shared cache store personal data.
8. Choose streaming by direction. For server to browser, server-sent events (one long HTTP response) are often enough. Use WebSocket for both directions in a browser, and gRPC streams between services.
9. Send large files over plain HTTP, whatever style the rest uses.
10. Give every call a time limit. Retry only calls that are safe to repeat, or that carry a key which makes the second one harmless.
11. To move to another style: put the new one beside the old one over the same functions, move one screen, compare errors, speed and server load, and set a date to finish or remove it. Old mobile apps may need the old API for a year or more.

## What must stay true
- **The same user gets the same permission decision through every API style and every path to an object.** Without a shared service-layer check, one route is protected and another is not. In GraphQL, a hidden object can be reached through a link from a visible one.
- **One request has a known upper limit for work.** Without cost limits, a short GraphQL query with nested lists, or many aliases of a slow field, can keep the database busy. Counting requests per minute does not stop it.
- **An event is sent if, and only if, the data change was saved.** Without an outbox, a crash between saving and sending loses the event, or a cancelled change is announced anyway.
- **Old clients keep working until you decide otherwise.** Without api-versioning rules, a removed field or reused message number breaks an app that you cannot update.

## Tests worth having
- **Same request, every style:** Run one table of users and objects, including an anonymous user and another customer, against each API style and each path to the object. Expect: The decisions are the same everywhere. An unknown route is refused.
- **Expensive query:** Send nested lists with the largest page size, hundreds of aliases, and the same query written with fragments (reusable parts of a query). Expect: Each is refused before it reaches the database. The version with fragments has the same cost as the one without.
- **Old client:** Run the client released a year ago against the new server. Expect: Its main screens work, or it gets a clear "please update" answer.
- **Broker down:** Stop the broker, change data, crash the sender, start both again. Then deliver one message twice. Expect: The message arrives after recovery, and the second copy changes nothing.

## mattermost/mattermost
Mattermost, a team chat server with web and mobile apps. License: Mixed, see LICENSE.txt (server source AGPL-3.0 or commercial, some directories Apache-2.0).

**Chose:** REST. It added GraphQL beside it to reduce requests, then removed it.

**Limits of this example:** The removal pull request gives no reason, and the public discussion ends without one. So this shows that a second style can be given up, not that GraphQL failed. We found no published comparison of speed or load.

**Code and documents:**
- In the current REST code, the endpoint checks access to the user and team, then filters the channels in the answer. https://github.com/mattermost/mattermost/blob/2b8ad742a8e5/server/channels/api4/channel_category.go#L30-L48
- A REST read can stop early when the client already has the current version. https://github.com/mattermost/mattermost/blob/2b8ad742a8e5/server/channels/api4/channel.go#L1733-L1735

**What the authors wrote** (the part after the quote is our reading):
- 2021-08-26 (issue): "Each new feature will now have to be exposed via REST as well as GraphQL, increasing development and maintenance effort." The proposal counted about 152 REST calls for one page load. It also named the price of two styles before the work began. https://github.com/mattermost/mattermost/issues/18272
- 2022-07-12 (pull request, merged): "They can be used to check whenever a user needs access to multiple entities." Permission checks written for one object at a time had to be rewritten for many at once, to ease the load on the database. https://github.com/mattermost/mattermost/pull/20634
- 2022-10-12 (pull request, merged): "clients can mistakenly call this with multiple channels and bring down the server." This field was costly and not loaded in batches. In GraphQL a client could ask for it for many channels at once, so the authors removed it. https://github.com/mattermost/mattermost/pull/21377
- 2023-10-12 (pull request, merged): "Goodbye, GraphQL" The server part was removed about 20 months after it was added. The pull request gives no reason. https://github.com/mattermost/mattermost/pull/24827
- 2023-10-10 (pull request, merged, comment): "The only place where the FF was enabled was in Community" The author says that the feature flag (a switch in the settings) had been on only on the project's own community server. So GraphQL was given up before general use. https://github.com/mattermost/mattermost/pull/24827#issuecomment-1754252649
- 2025-04-23 (pull request, merged): "removing the underlying support that used to enable GraphQL but which is no longer needed" Leftovers in the data layer were still being cleaned up in 2025. Permission logic moved back into the API layer. https://github.com/mattermost/mattermost/pull/30848

## saleor/saleor
Saleor, an online shop backend in Python for shops, admin screens and partner apps. License: BSD-3-Clause.

**Chose:** GraphQL only, with several limits for each request.

**Limits of this example:** The cost numbers are set by hand and must be kept up to date. The authors write that aliases are not yet counted well in the cost, so there is a separate limit.

**Code and documents:**
- The cost is worked out from the query text and variables. A query over the limit gets an error instead of being run. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/graphql/views.py#L490-L512
- Cost is one of several limits. Others cover page size, queries per request, aliases and changes per request. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/settings.py#L901-L915
- A permission can be attached to a single field, not only to a whole request. https://github.com/saleor/saleor/blob/30e96205b5ec/saleor/graphql/core/fields.py#L60-L65

**What the authors wrote** (the part after the quote is our reading):
- 2023-04-26 (pull request, merged): "Queries 1 and 2 give the same results but have different" The same query written with a fragment was counted as 300 instead of 10200. A wrong cost calculation is a way around the limit. https://github.com/saleor/saleor/pull/12682
- 2026-04-08 (commit): "Fixes the unlimited number of aliases and mutations in GraphQL by adding two new validators and two new settings" Although a cost check already existed, a security fix still had to limit aliases and changes per request. https://github.com/saleor/saleor/commit/f0371bdd4caf

## usememos/memos
Memos, a self-hosted notes application with a Go server and a browser app. License: MIT.

**Chose:** One set of .proto files. The browser uses Connect, a gRPC variant that works in browsers, and other clients can use REST generated from the same files.

**Limits of this example:** We read the code and did not run it. The handler we read serves REST, Connect and live updates, and we found no plain gRPC server in this version. Files and live updates still use separate HTTP routes. The pull request that moved to Connect gives no reason.

**Code and documents:**
- One definition generates Go code, Connect handlers, the REST gateway, an OpenAPI file and TypeScript types. https://github.com/usememos/memos/blob/b1a94e3808e4/proto/buf.gen.yaml#L10-L31
- REST and Connect share one permission object. The REST side must first find out which call a web address belongs to, and an unknown one is treated as protected. It also forbids caches from storing answers. https://github.com/usememos/memos/blob/b1a94e3808e4/server/api/api.go#L145-L189
- Live updates to the browser use server-sent events, not a gRPC stream. https://github.com/usememos/memos/blob/b1a94e3808e4/server/api/sse_handler.go#L21-L47

**What the authors wrote** (the part after the quote is our reading):
- 2025-12-09 (commit): "Migrates attachment and avatar binary serving from gRPC endpoints to a new dedicated HTTP fileserver package, fixing Safari video playback issues" Safari needs to ask for parts of a video. Normal HTTP file serving supports that, and the old gRPC endpoint did not. https://github.com/usememos/memos/commit/1cf047707b0d
- 2025-12-11 (commit): "service was using grpc.SetHeader() which only works for native gRPC." Right after the move to Connect, login code still depended on one protocol and gave errors for browser clients. https://github.com/usememos/memos/commit/3d893a73942d
- 2026-07-26 (commit): "Resolve Gateway procedures from matched HTTP bindings before authorization." The generated REST side did not know the name of the call when the permission check ran, so the check needed its own lookup. Two styles from one file still need a permission test on each. https://github.com/usememos/memos/commit/415a3ec73d7a

## openedx/openedx-events
The event library of Open edX, a platform for online courses made of several services. License: Apache-2.0.

**Chose:** Messages for facts that other services react to, sent through Redis or Kafka. Calls that need an answer stay calls.

**Limits of this example:** An outbox was described in a decision record, but in this repository we found no code for it. The record is still marked as provisional. By its own reasoning, events can be lost until then.

**Code and documents:**
- The project's own rule for when to use the event bus, and when to wait for an answer instead. https://github.com/openedx/openedx-events/blob/2cd2371c3b8f/docs/concepts/event-bus.rst#L114-L121
- Sending right away can announce a change that is later cancelled. Sending after saving can lose the event if the service crashes or the broker is down. https://github.com/openedx/openedx-events/blob/2cd2371c3b8f/docs/decisions/0015-outbox-pattern-and-production-modes.rst#L30-L35

**What the authors wrote** (the part after the quote is our reading):
- 2023-07-21 (issue): "there is not a great story for recovery from event producing issues" Messages were in use before there was a plan for a broker that is down. The issue is still open. https://github.com/openedx/openedx-events/issues/251
- 2026-04-22 (pull request, merged): "it was never implemented AFAIK" The option to send only after saving was planned in the decision record in 2023. The code was merged in September 2026, and the option is off by default. The author says the new options do not give the strong ordering of the planned outbox. https://github.com/openedx/openedx-events/pull/570

## Lessons
- Too many requests is a reason to look at one screen, not yet a reason for a new API style. Mattermost added GraphQL for this and later removed it.
- Set a date to finish or remove a second style. Mattermost was still cleaning up in 2025.
- GraphQL limits are part of the first release. Saleor needed a cost table, a fix for fragments, and separate limits for aliases and changes.
- Generating two styles from one file removes double work on types, not on permissions, headers or caching. Memos had to repair the first two.
- Do not send files through your typed API only because it is there. Browsers expect normal HTTP for video.
- A message is not a faster call. Open edX uses it only where no answer is needed, and still has the problem of lost events.

## What this does not show
No example gives a measured before and after for speed, server load or development time. We found no stated reason why Mattermost removed GraphQL or why Memos chose Connect. No example shows plain gRPC between internal services or gRPC streams, so those points are our own summary, as are the flow, invariants and tests.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/choose-an-api-style/
