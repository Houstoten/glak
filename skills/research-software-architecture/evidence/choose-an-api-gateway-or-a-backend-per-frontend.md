# Put nothing, a proxy, an API gateway or a backend per frontend between clients and services

Decide what stands between your web pages and apps and the programs that answer them, and which work belongs there.

## In short

**Usual way:** An ordinary application has one backend behind a reverse proxy or the load balancer of its hosting platform, and nothing else. The ASP.NET Core documentation calls the reverse proxy a common setup, but we found no survey that counts it. In our judgement, a gateway product becomes usual only with several public services or outside developers. A backend for each frontend is recommended only when the clients need really different things.

**Choices:**
- Nothing of your own, only the hosting platform's entry or one reverse proxy. Fits when: There is one main backend, or a few whose addresses never matter to clients. A reverse proxy, such as nginx, Caddy or a cloud load balancer, receives all requests, handles HTTPS and passes them on. This is the option to start with, and most teams need neither a gateway product nor a backend for each frontend.
- An API gateway, a ready product that you configure. Fits when: Several services share one public address, and you need the same key check, request limits, routing and access log for all of them. It is most useful when outside developers call your API, or when the services are written in different languages.
- A backend for each frontend, a small server owned by the team of one app. Fits when: Web, mobile or partner clients need really different data, one screen needs answers from several services, or browser code should not hold access tokens. The team that builds the screen also changes this server.
- GraphQL as the joining layer. Fits when: Several clients read connected data from several services in different combinations, and somebody owns the common schema (the list of types and fields) for years.

**Traps:**
- **A user can only see objects that the service itself allows.** Without permission checks in the service-layer, one wrong route or a second way into the network shows all data. A gateway knows who calls, but not who owns invoice 17.
- **One slow service does not stop every screen.** Without a timeout for each call and graceful-degradation, the joining layer waits, its connections run out, and pages fail that never needed the slow service.
- **A business rule exists once, whichever client asks.** Without a service-layer below the entry, the mobile backend and the web backend calculate different prices.
- **The entry is not the single part whose failure stops everything, if that matters to you.** Without load-balancing over several copies, a bad setting or a restart of the gateway is an outage of the whole product.

**Try first:** Call a service directly from outside, and send a false user header through the gateway. Expect: The first call cannot connect or is refused. The false header is removed or ignored.

**Sources:**
- ASP.NET Core documentation, Host on Linux with Nginx: "A reverse proxy is a common setup for serving dynamic web apps." https://learn.microsoft.com/en-us/aspnet/core/host-and-deploy/linux-nginx
- IVAO, a network for flight simulation fans, with 15 small services behind the gateway Kong, 2025: Login and access rules ran in a self-written gateway plugin in another language. At busy times, with over 500 requests per second, the gateway often crashed or dropped requests. More copies did not help. The team moved the checks into a shared library in the services, and the gateway problems stopped. https://dev.to/ivao/why-we-moved-api-authentication-from-the-gateway-to-our-microservices-d4n
- immich-app/immich: Nothing of its own in between. People who run it may put their own reverse proxy in front. https://github.com/immich-app/immich/blob/ec51a9f6d673/nginx/templates/default.conf.template#L61-L71
- supabase/supabase: A gateway product with a settings file in the repository. Envoy replaced Kong as the default in 2026. https://github.com/supabase/supabase/blob/d8f8ed650dd3/docker/docker-compose.yml#L71-L83
- openedx/enterprise-access: A backend for each frontend, placed inside an existing service and not run as a new one. https://github.com/openedx/enterprise-access/blob/0590b2f111d5/docs/decisions/0006-api-specification-for-enterprise-mfes.rst#L33-L36

## Choices
- **Nothing of your own, only the hosting platform's entry or one reverse proxy.** Fits when: There is one main backend, or a few whose addresses never matter to clients. A reverse proxy, such as nginx, Caddy or a cloud load balancer, receives all requests, handles HTTPS and passes them on. This is the option to start with, and most teams need neither a gateway product nor a backend for each frontend. Costs: Every service checks login itself. When clients must know several services, addresses and rules leak into the clients. Even a simple proxy has limits for time, size and open connections that must fit your application.
- **An API gateway, a ready product that you configure.** Fits when: Several services share one public address, and you need the same key check, request limits, routing and access log for all of them. It is most useful when outside developers call your API, or when the services are written in different languages. Costs: One more program on the path of every request. If it is down, everything is down. Its settings are code that needs tests, review and updates. Rules for single endpoints tend to collect there, far from the team that owns the endpoint.
- **A backend for each frontend, a small server owned by the team of one app.** Fits when: Web, mobile or partner clients need really different data, one screen needs answers from several services, or browser code should not hold access tokens. The team that builds the screen also changes this server. Costs: One more service to run for each client type. Business rules get copied into each of them if nobody watches. If it keeps the login in a cookie, it also needs protection against requests that other websites send in the user's name. If two apps ask for the same things, two backends are double work.
- **GraphQL as the joining layer.** Fits when: Several clients read connected data from several services in different combinations, and somebody owns the common schema (the list of types and fields) for years. Costs: Someone must write and maintain the code that loads data from each service, in batches and with time limits. You need limits for expensive queries. All client teams depend on this one service. See choose-an-api-style for GraphQL itself.

## What most teams do
An ordinary application has one backend behind a reverse proxy or the load balancer of its hosting platform, and nothing else. The ASP.NET Core documentation calls the reverse proxy a common setup, but we found no survey that counts it. In our judgement, a gateway product becomes usual only with several public services or outside developers. A backend for each frontend is recommended only when the clients need really different things.

**The examples below:** Immich follows the usual way. Supabase has a gateway because it joins several ready programs under one address. Open edX and Artsy have joining layers because one screen or app needs data from many services, which most small teams do not have.
- ASP.NET Core documentation, Host on Linux with Nginx (official docs): "A reverse proxy is a common setup for serving dynamic web apps." The plain proxy is described as the common case. https://learn.microsoft.com/en-us/aspnet/core/host-and-deploy/linux-nginx
- Azure Architecture Center, API gateways (official docs): "Use built-in API gateway and ingress solutions provided by your platform" Even with several services, the advice is to use what the platform has before running a gateway of your own. https://learn.microsoft.com/en-us/azure/architecture/microservices/design/gateway
- Azure Architecture Center, Backends for Frontends pattern (official docs): "Interfaces make the same or similar requests to the backend." This stands in the list of cases where a backend for each frontend might not be suitable. https://learn.microsoft.com/en-us/azure/architecture/patterns/backends-for-frontends

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **IVAO, a network for flight simulation fans, with 15 small services behind the gateway Kong, 2025:** Login and access rules ran in a self-written gateway plugin in another language. At busy times, with over 500 requests per second, the gateway often crashed or dropped requests. More copies did not help. The team moved the checks into a shared library in the services, and the gateway problems stopped. "the auth layer wasn't directly in the code they were working on" **For you:** Use the gateway for routing and keep rules for single endpoints in the services. Be careful with your own plugins, because a fault there stops everything. https://dev.to/ivao/why-we-moved-api-authentication-from-the-gateway-to-our-microservices-d4n
- **SoundCloud, a music service that has used this pattern since 2013, 2021:** Separate backends for mobile, web and partners let teams work alone and release several times a day. Over the years dozens appeared. Rules about who may see a track had to be repeated in each of them, and this caused many problems. "this logic can end up duplicated multiple times, with diverging and inconsistent implementations that drift apart over time" **For you:** Before you add a second backend for a frontend, decide where permission rules live. Two or three developers for all clients rarely need more than one backend. https://developers.soundcloud.com/blog/service-architecture-1
- **Phil Calçado, who worked at SoundCloud when the pattern started there, 2015:** Web and mobile apps used the same public API. One page needed many requests, and every change had to suit all apps and outside developers. For a new iOS app the team got its own backend, and later moved the joining of data for a screen into it. "it was even worse for our growing mobile user base that often used unreliable and slow wireless networks" **For you:** The good reasons were slow mobile networks and teams that waited for each other. If you have neither, one combined endpoint is cheaper. https://philcalcado.com/2015/09/18/the_back_end_for_front_end_pattern_bff.html

## Patterns in it
- [Reverse Proxy](patterns/reverse-proxy.md): Receives all requests, handles HTTPS and passes them to the application. Often the only entry you need.
- [API Gateway](patterns/api-gateway.md): Gives all services one address, and does the general work of routing, key checks, limits and access logs.
- [Backend for Frontend](patterns/backend-for-frontend.md): Joins and shapes data for one kind of client, next to the team that builds this client.
- [GraphQL](patterns/graphql.md): Lets several clients choose fields from one schema that joins several services.
- [Service Layer](patterns/service-layer.md): Keeps business rules and object permissions in the services, so that nothing depends on the way a request came in.
- [Timeout](patterns/timeout.md): Limits each call from the joining layer. The limits must fit together from the outside to the inside.
- [Graceful Degradation](patterns/graceful-degradation.md): Returns the parts of a screen that work when one service is down, together with a mark for the missing part.
- [Rate Limiting](patterns/rate-limiting.md): Stops one caller from using all capacity. A gateway is a good place for the general limit.
- [Correlation ID Propagation](patterns/correlation-id-propagation.md): Passes one request id through the entry and every service, because one more step makes errors harder to follow.
- [Cross-Origin Resource Sharing](patterns/cors.md): Says which web pages may call you. Set it in one layer only.
- [CSRF Protection](patterns/csrf-protection.md): Refuses changes that another website sends with the user's cookie. Needed when a backend for a frontend keeps the login in a cookie.
- [Load Balancing](patterns/load-balancing.md): Spreads requests over several copies, also of the gateway itself.

## Related pages
- [Rate-limit a public API](rate-limit-a-public-api.md)
- [Choose an API style: REST, GraphQL, gRPC or messages](choose-an-api-style.md)
- [Restart without dropping requests](restart-without-dropping-requests.md)
- [Connect an application to a language model and keep the model replaceable](connect-an-app-to-language-models.md)

## How it fits together
Our summary, not evidence.
1. Write down the real problem. Examples are: clients must know five addresses, each service checks keys in its own way, or the start screen makes twelve calls. If you cannot name one, use only a reverse proxy.
2. Try the smallest fix first. For many calls on one screen, add one combined endpoint to the existing backend. For HTTPS, size limits and routes, configure the proxy you already have.
3. Sort the work. In the entry: HTTPS, routing, general request limits, a first check that the key or token is valid, request ids and access logs. In the services: may this user see this object, business rules, validation and prices. In a backend for a frontend: joining, choosing and formatting for one client.
4. Do not trust a request only because it came through the entry. A gateway never replaces the permission check inside the service. Keep the services unreachable from outside, and let the entry remove identity headers that clients send. A service should accept an identity only as a token that it can check, or over a connection that proves the entry sent it. It must still check permission for each object.
5. Tell each service which proxies it may believe about the caller's network address. Otherwise all users look like one, or a client can invent an address and pass the request limit.
6. Prefer the entry that your platform offers over your own program. Write your own only for joining and shaping data.
7. Give each backend for a frontend to the team of that frontend. If the web and mobile apps ask for the same things, let them share one.
8. Let the joining layer call services at the same time, with a time limit for each call and one for the whole. Decide which parts of a screen may be missing.
9. Line up the limits. The total time at the entry must be longer than at the service, or the user gets an error while the work goes on. Check uploads, downloads, streams and open connections separately, because a short total limit cuts them off. Retry in one layer only.
10. Handle cross-origin rules (CORS, which web pages may call you) and security headers in one place only. Two layers that both set them can break the browser's check.
11. Cache only answers that are the same for everybody, or make the user part of the key. A shared cache at the entry can otherwise show one user's data to another.
12. Keep the entry's settings in the repository. Test them with real requests for each route, including one without a key and one with a wrong key. Run at least two copies if an outage matters.
13. To add an entry later, first let it pass everything on unchanged under the old address. Then move one task at a time, and remove it from the services only when the entry has done it safely for a while. Never move the permission check for objects out of the service. Keep a way back. Remove an entry in the same careful way.

## What must stay true
- **A user can only see objects that the service itself allows.** Without permission checks in the service-layer, one wrong route or a second way into the network shows all data. A gateway knows who calls, but not who owns invoice 17.
- **One slow service does not stop every screen.** Without a timeout for each call and graceful-degradation, the joining layer waits, its connections run out, and pages fail that never needed the slow service.
- **A business rule exists once, whichever client asks.** Without a service-layer below the entry, the mobile backend and the web backend calculate different prices.
- **The entry is not the single part whose failure stops everything, if that matters to you.** Without load-balancing over several copies, a bad setting or a restart of the gateway is an outage of the whole product.
- **A failed request can be followed through all steps.** Without correlation-id-propagation, the user sees an error from the gateway, and nobody knows which service caused it.

## Tests worth having
- **Around the gateway:** Call a service directly from outside, and send a false user header through the gateway. Expect: The first call cannot connect or is refused. The false header is removed or ignored.
- **Slow service:** Let one of the joined services wait for a minute. Expect: The answer arrives within the total limit, with the missing part marked. Other screens stay fast.
- **Long transfer:** Upload and download a very large file, keep a stream open for ten minutes and a WebSocket idle, all through the entry. Expect: Each works or ends by a limit that you chose and wrote down.
- **Restarted service:** Replace one service so that it gets a new network address while requests continue. Expect: The entry finds the new address within the time you accept.
- **Entry restarts:** Restart one copy of the entry, and load a wrong setting. Expect: Users notice nothing in the first case. In the second, the check before the release stops it.
- **Two users, one cache:** Ask for one address as two users. Expect: Each gets their own data.

## immich-app/immich
Immich, a self-hosted photo application with one server for the web page and the mobile app. License: AGPL-3.0-only.

**Chose:** Nothing of its own in between. People who run it may put their own reverse proxy in front.

**Limits of this example:** It is installed by its users, so HTTPS and the proxy are their job, and they can get the settings wrong. The pull request lists what changed, but gives no measured gain.

**Code and documents:**
- Before the change, in version 1.87.0, a proxy container sent some addresses to the server and the rest to a web container. https://github.com/immich-app/immich/blob/ec51a9f6d673/nginx/templates/default.conf.template#L61-L71
- Today the server itself is reached directly. https://github.com/immich-app/immich/blob/bd79aa9afde9/docker/docker-compose.yml#L13-L27
- The same program answers the API and sends the files of the web page. https://github.com/immich-app/immich/blob/bd79aa9afde9/server/src/app.common.ts#L62-L83

**What the authors wrote** (the part after the quote is our reading):
- 2023-11-15 (pull request, merged): "using expressjs to serve the static web build from" The web container and the proxy container were removed. In the same change the web page was turned into plain files. https://github.com/immich-app/immich/pull/5069
- 2025-12-02 (pull request, merged): "has the potential to cause OOM on the reverse proxy server" Even a plain proxy needs settings that fit. With its default setting, nginx first stored whole uploads, and the author's proxy ran out of memory. https://github.com/immich-app/immich/pull/24351

## supabase/supabase
Supabase, a backend platform. We looked at the version for your own server, which joins separate programs for login, data, files and functions. License: Apache-2.0.

**Chose:** A gateway product with a settings file in the repository. Envoy replaced Kong as the default in 2026.

**Limits of this example:** This is a platform and not an ordinary application. The setup has one copy of the gateway. Its settings do more than routing, because they also translate API keys, and that is where one of the mistakes happened. We read the settings and did not run them.

**Code and documents:**
- The gateway has a neutral name and still answers to the old name, so the other programs did not need new addresses. https://github.com/supabase/supabase/blob/d8f8ed650dd3/docker/docker-compose.yml#L71-L83
- Most routes have no total time limit now. The gateway ends a connection after five minutes in which nothing happens. The route for functions keeps a total limit of its own. https://github.com/supabase/supabase/blob/d8f8ed650dd3/docker/volumes/api/envoy/lds.template.yaml#L22-L25

**What the authors wrote** (the part after the quote is our reading):
- 2026-07-21 (pull request, merged): "free mode removed in 3.10" The reason for the change was the future of the product, not speed. They judged that the open-source line of Kong was no longer moving. Kong stayed available as an option. https://github.com/supabase/supabase/pull/48153
- 2026-10-13 (pull request, merged): "Storage downloads that take longer than 30s get cut off with a" One time limit for nearly all routes broke long downloads, and the client still saw status 200. https://github.com/supabase/supabase/pull/51620
- 2026-11-03 (pull request, merged): "so a function that restricts origins never gets a say" The gateway answered the browser's cross-origin check itself and replaced the stricter rule of the service behind it. https://github.com/supabase/supabase/pull/52709
- 2026-12-15 (pull request, merged): "Auth schemes are case-insensitive" The gateway did not accept a login header in lower case and treated a signed-in user as a visitor. Handling identity in the entry needs its own tests. https://github.com/supabase/supabase/pull/55309

## openedx/enterprise-access
A Django service of Open edX for company customers. One part of it is a backend for the pages of the learner portal and the checkout. License: AGPL-3.0-only.

**Chose:** A backend for each frontend, placed inside an existing service and not run as a new one.

**Limits of this example:** Loading the page can also enroll the learner in courses, so it is not only reading. The status stays 200 unless the code sets another, so the page must look at the list of errors. The text for developers contains the original error message. We found no measurement of faster pages.

**Code and documents:**
- An earlier reason for joining work on the server. The page needed one request for each course run. https://github.com/openedx/enterprise-access/blob/0590b2f111d5/docs/decisions/0006-api-specification-for-enterprise-mfes.rst#L33-L36
- The steps for one screen, and how a failure is logged and added to the answer. https://github.com/openedx/enterprise-access/blob/0590b2f111d5/enterprise_access/apps/bffs/handlers.py#L94-L116
- Errors are collected next to the data, so the page can show the rest. https://github.com/openedx/enterprise-access/blob/0590b2f111d5/enterprise_access/apps/bffs/context.py#L72-L85
- The cache keys contain the user, so one person does not get the data of another. https://github.com/openedx/enterprise-access/blob/0590b2f111d5/enterprise_access/apps/bffs/api.py#L33-L46

**What the authors wrote** (the part after the quote is our reading):
- 2024-11-01 (pull request, merged): "responsible for making the API calls and performing transformations" The task of this layer is to call the services and shape the data for one frontend. https://github.com/openedx/enterprise-access/pull/581
- 2024-11-25 (pull request, merged): "Invalidates cached data when side effects occur" Caching followed a few weeks later. It brought the extra work of clearing the cache after each change. https://github.com/openedx/enterprise-access/pull/600

## artsy/metaphysics
The GraphQL service of Artsy, an art marketplace. Its website and mobile app use it to reach several internal services. License: MIT.

**Chose:** GraphQL as the joining layer, with hand-written code that loads from each service.

**Limits of this example:** This is one company's setup, with many internal services. The limit for query depth and the time limit for single fields are off unless they are configured, and we cannot see the values in production. We found no written comparison with a simpler way.

**Code and documents:**
- One API for the website and the mobile app. https://github.com/artsy/metaphysics/blob/6b8366385c6d/README.md#L3-L12
- The current rule. New services are called over plain HTTP, and their schemas are not merged automatically. https://github.com/artsy/metaphysics/blob/6b8366385c6d/docs/adding_a_new_rest_microservice.md#L3-L4
- An option for loading the data of one user without the shared cache. https://github.com/artsy/metaphysics/blob/6b8366385c6d/src/lib/loaders/api/index.ts#L40-L41
- Each call to a service ends after five seconds unless configured otherwise. https://github.com/artsy/metaphysics/blob/6b8366385c6d/src/config.ts#L218-L223

**What the authors wrote** (the part after the quote is our reading):
- 2026-12-15 (pull request, merged): "Stitching wrapped the whole schema, which hid a few things" They removed the automatic merging of other services' schemas. It had hidden, for example, that a wrong number could clear a price. This was merged a week before we checked. In the pull requests we read, we found no general reason for the whole move. https://github.com/artsy/metaphysics/pull/8306
- 2026-02-12 (pull request, merged): "so that requests from Tool are not cached in data loaders" Requests with a login had used a cached way of loading, and got one without a cache. https://github.com/artsy/metaphysics/pull/7445
- 2018-06-21 (pull request, merged): "This was in production from today" A change of the time limits lost some measurements and was followed by growing memory use, and it was taken back within two hours. Work on the shared entry affects every client. https://github.com/artsy/metaphysics/pull/1127

## Lessons
- Start without an extra layer. Immich removed its own proxy and kept one program.
- A gateway is a program with bugs and settings of its own. The Supabase repairs concern time limits, cross-origin rules and login headers.
- Choose a gateway also by its licence and future, and keep its name and settings replaceable.
- A backend for one frontend can begin as a folder in a service you already have.
- Do not merge schemas automatically only to save typing. Artsy took this out again in 2026 and writes the connections by hand.

## What this does not show
['None of the projects compares two of the options with numbers for speed, cost or failures.', 'The order in which to try the options, the split of work between entry and service, and the steps for adding or removing an entry are our advice.', 'No example shows an API for paying outside developers, where a gateway product is most useful.']

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/choose-an-api-gateway-or-a-backend-per-frontend/
