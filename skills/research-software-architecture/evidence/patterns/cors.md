# Cross-Origin Resource Sharing

Tell browsers which other websites may read the answers of your API, by response headers with a short list of allowed origins.

Also called: CORS, CORS Headers, Access-Control-Allow-Origin, Preflight Request, Blocked by CORS Policy

## Seen in these pages
- [Put nothing, a proxy, an API gateway or a backend per frontend between clients and services](../choose-an-api-gateway-or-a-backend-per-frontend.md): Says which web pages may call you. Set it in one layer only.

## In a real project: mastodon/mastodon
Social network server that people host themselves, with a public API used by many web clients.

- What it does: Any website may call the API, because clients are made by many people. Browsers may not include cookies in these calls, so a client needs an access token. Only listed paths are open.
- Limits: The wildcard fits a public API that uses tokens. An API that uses cookies needs a list of exact origins instead.
- All origins, no credentials, a list of paths with methods, and the response headers that scripts may read. https://github.com/mastodon/mastodon/blob/aa681189f3ef/config/initializers/cors.rb#L10-L27
- 2018-12-10 (pull request, merged): "rack-cors being called before the application router, it does not follow the redirection" Two addresses showed the same profile, but only one had the headers. CORS rules work on the address in the request, not on the page behind it. https://github.com/mastodon/mastodon/pull/9485
- 2026-05-06 (commit): "Expose `mastodon-async-refresh` response header through CORS" Each new response header that web clients need must be added to the list. https://github.com/mastodon/mastodon/commit/194b8898736f

## Problem
A page from app.example.com calls api.example.com. The browser sends the request but hides the answer from the page, because the two are different origins (an origin is scheme, host and port together). The console says "blocked by CORS policy".

## How it works
The server names the origins that may read its answers. The browser sends an Origin header. If the origin is on your list, answer with Access-Control-Allow-Origin set to exactly that origin, and add Vary: Origin so that caches keep the answers apart. For requests that a plain form could not send, such as JSON or an Authorization header, the browser first asks with an OPTIONS request, the preflight. Answer it before the login check, because it carries no cookies, and list the allowed methods and headers.

## Fits when
- A browser app and its API are on different hosts and you control the API
- You offer a public API or files for use in other websites

## Leave it out when
- Page and API can share one origin through a path such as /api in the proxy or framework; no CORS is needed then
- The caller is a server or a mobile app; CORS does not apply to them
- The other API is not yours; call it from your own server, for example with backend-for-frontend

## Costs
- A preflight adds a round trip until the browser has stored the answer
- Errors are hard to understand, because scripts do not see the reason

## Instead of it
- [Backend for Frontend](backend-for-frontend.md): Take it when your own server can call the other API. The browser then talks to one origin only.

## Often used together in the pages
[Correlation ID Propagation](correlation-id-propagation.md), [Graceful Degradation](graceful-degradation.md), [Load Balancing](load-balancing.md), [Reverse Proxy](reverse-proxy.md), [Timeout](timeout.md), [Service Layer](service-layer.md)
