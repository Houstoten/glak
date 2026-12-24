# Reverse Proxy

Put one web server in front of the application servers, so that HTTPS, static files, routing and slow clients are handled in one place.

Also called: nginx in front of the app, Web Server in Front of the Application, TLS Termination, Ingress, Edge Proxy

## Seen in these pages
- [Put nothing, a proxy, an API gateway or a backend per frontend between clients and services](../choose-an-api-gateway-or-a-backend-per-frontend.md): Receives all requests, handles HTTPS and passes them to the application. Often the only entry you need.
- [Use a hosted service, or run ready-made open-source software on your own server](../run-ready-made-software-on-your-own-server.md): One entry point that handles HTTPS and passes requests to applications that listen only on the server itself.
- [Rate-limit a public API](../rate-limit-a-public-api.md): Sets the header with the client address. The limit may use that address only if your own proxy wrote it.
- [Restart without dropping requests](../restart-without-dropping-requests.md): Must notice that an instance is stopping before that instance closes its connections.

## In a real project: mastodon/mastodon
Mastodon, a social network that people and organisations host themselves.

- What it does: The nginx configuration that comes with it is the public entry. It ends HTTPS, sends files from disk, passes pages and API calls to the Rails server on port 3000, and passes live updates to a separate streaming server on port 4000.
- Limits: This is a template for one server. A large site puts more in front, such as a load balancer or a CDN.
- Live updates go to their own server, with buffering off and the Upgrade header passed on for websockets. https://github.com/mastodon/mastodon/blob/aa681189f3ef/dist/nginx.conf#L127-L143
- All other requests go to Rails with the original host, address and scheme. The proxy also keeps some answers. https://github.com/mastodon/mastodon/blob/aa681189f3ef/dist/nginx.conf#L145-L168
- 2026-11-03 (pull request, merged): "Fix “Forwarded” header being used inappropriately" The change makes nginx empty the Forwarded header and makes the application prefer the X-Forwarded headers. The authors give no longer reason. We read it as protection against a value that a client writes itself. https://github.com/mastodon/mastodon/pull/41481

## Problem
An application server is good at running your code. It is often poor at the rest: managing certificates, sending files, waiting for phones on slow networks, and sharing one address between several programs. If every service does this itself, the settings differ and each one is open to the internet.

## How it works
Only the proxy is reachable from outside. It accepts the connection, ends the encryption (TLS termination), chooses a backend by host name or path, sends the request on, and returns the answer. It can serve static files itself, compress and cache answers, and limit size and time. It passes on the original host, client address and scheme in headers, because the application now sees only the proxy's connection. The proxy may be nginx, Caddy, HAProxy or Traefik, a Kubernetes ingress controller, or the load balancer of a cloud or hosting platform.

## Fits when
- You run the application on your own servers or in your own cluster
- Several programs share one domain, for example a website, an API and a websocket server
- The application server is not meant to face the internet directly

## Leave it out when
- A hosting platform or cloud load balancer already gives you HTTPS and routing. Use that, and do not add a second proxy without a reason
- You need logins, quotas and API keys for many APIs in one place; use api-gateway
- The main problem is distance to users or heavy file traffic; use cdn

## Costs
- One more part that can fail and that needs updates. For high availability it needs a second copy
- Timeouts and size limits now exist in two places and must fit together
- Wrong handling of forwarded headers gives wrong links, wrong client addresses or a way around access rules

## Instead of it
- [Content Delivery Network (CDN)](cdn.md): Take a CDN when users are far away or files make up most of the traffic. It is a reverse proxy in many places, run by a supplier.
- [API Gateway](api-gateway.md): Take a gateway when many APIs need shared logins, quotas and keys, not only HTTPS and routing.

## Often used together in the pages
[Timeout](timeout.md), [Load Balancing](load-balancing.md), [API Gateway](api-gateway.md), [Rate Limiting](rate-limiting.md), [Correlation ID Propagation](correlation-id-propagation.md), [Graceful Degradation](graceful-degradation.md)
