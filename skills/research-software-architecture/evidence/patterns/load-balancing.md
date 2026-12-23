# Load Balancing

Spread requests over several interchangeable instances, so that no instance is overloaded while others are idle and the loss of one is hardly noticed.

Also called: Load Balancer, Server Pool, Request Distribution, Client-Side Load Balancing

## Seen in these pages
- [Put nothing, a proxy, an API gateway or a backend per frontend between clients and services](../choose-an-api-gateway-or-a-backend-per-frontend.md): Spreads requests over several copies, also of the gateway itself.
- [Choose an API style: REST, GraphQL, gRPC or messages](../choose-an-api-style.md): With gRPC, connections stay open for long, so calls must be balanced one by one, not per connection.
- [Restart without dropping requests](../restart-without-dropping-requests.md): Sends new requests only to ready instances. It is needed as soon as more than one instance serves the traffic.

## In a real project: traefik/traefik
Traefik, a reverse proxy that sends web requests to the services behind it.

- What it does: The "p2c" option picks two healthy servers at random and takes the one with fewer open requests. Servers that are shutting down get no new requests, except from clients with a sticky session.
- Limits: Each Traefik process counts only its own open requests, so several copies do not see each other's load.
- Two different healthy servers are chosen, and the one with fewer open requests wins. https://github.com/traefik/traefik/blob/65afa7ef5788/pkg/server/service/loadbalancer/p2c/p2c.go#L217-L237
- The reason in the code. Our explanation of "herd": balancers that all pick the least busy server send their requests to the same one. https://github.com/traefik/traefik/blob/65afa7ef5788/pkg/server/service/loadbalancer/p2c/p2c.go#L40-L44
- 2026-09-23 (pull request, merged): "the server following the first pick was twice as likely to become the second candidate" A small error in the random choice gave some servers more work. Test the real distribution, not only that every server is used. https://github.com/traefik/traefik/pull/13644
- 2026-09-15 (issue): "inflight counters reset on configuration reload, degrading to random selection for long-lived connections" Reported by a user and still open when we looked. Counts of open requests are weak when connections live for days. https://github.com/traefik/traefik/issues/13913

## Problem
Ten instances run, but two are at full CPU and time out while the other eight have little to do. Clients keep long HTTP/2 or gRPC connections, and the balancer chose an instance only once, when each connection was opened. New instances added during the peak get almost nothing.

## How it works
Put a choice in front of the instances and make it for each unit of work. A layer 4 balancer chooses per connection; it is cheap and works for any protocol, but one busy connection stays on one instance. A layer 7 balancer reads the protocol and chooses per request. The choice can also be made in the client, which saves a hop but puts instance lists, health and the algorithm in every client. Round robin is fine when requests cost about the same. When they differ, use the number of unfinished requests: pick two instances at random and take the one with fewer.

## Fits when
- Two or more instances can each serve any request, with shared state kept outside of them
- Instances are added, replaced or lost while traffic continues
- A few long connections carry many requests, which needs balancing per request

## Leave it out when
- Only one instance may do the work, such as a database primary; use failover
- Each instance owns part of the data; route by key with sharding or consistent-hashing
- The work can wait; let instances take jobs from a queue with competing-consumers, which needs no guess about load
- The shared database is the bottleneck; more instances behind a balancer only add load to it

## Costs
- The balancer is in the path of every request and adds a hop, a timeout and a place to misconfigure
- An instance that fails fast looks idle and attracts more traffic in every least-loaded method

## Instead of it
- [Competing Consumers](competing-consumers.md): Let several identical consumers take messages from one queue, so that each message goes to one of them and more consumers give more throughput.
- [Consistent Hashing](consistent-hashing.md): Map keys to a changing set of nodes so that every client computes the same owner, and adding or removing a node moves only about that node's share of the keys.

## Often used together in the pages
[Reverse Proxy](reverse-proxy.md), [Timeout](timeout.md), [Service Layer](service-layer.md), [Backend for Frontend](backend-for-frontend.md), [GraphQL](graphql.md), [Correlation ID Propagation](correlation-id-propagation.md)
