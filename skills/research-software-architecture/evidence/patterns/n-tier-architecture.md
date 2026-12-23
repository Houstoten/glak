# N-Tier Architecture

Run the user interface, the business logic and the data store as separate parts on the network, so that each can be scaled and protected on its own.

Also called: Three-Tier Architecture, 3-Tier Architecture, Multi-Tier Architecture, Web, Application and Database Tiers, Frontend, Backend and Database

## In a real project: penpot/penpot
Penpot, a design tool for teams that runs in the browser and can be self-hosted.

- What it does: Three main tiers in separate containers. A web server delivers the browser app and passes API calls on, the backend holds the rules, and PostgreSQL stores the data. The frontend container gets no database settings.
- Limits: All containers share one Docker network in this file, so the network does not stop the web tier from reaching the database. The admin console is a second program that connects to the database.
- The three tiers as the project describes them. https://github.com/penpot/penpot/blob/857d7fcac751/docs/technical-guide/developer/architecture/index.md#L10-L13
- The backend gets the database settings and starts only when the database is healthy. https://github.com/penpot/penpot/blob/857d7fcac751/docker/images/docker-compose.yaml#L141-L161
- 2025-01-21 (commit): "Ensure that postgresql and redis are running before starting Penpot services" Separate tiers also start separately. The backend must wait until the data tier is ready. https://github.com/penpot/penpot/commit/c0c3c606451f

## Problem
If the web server, the business code and the database run on one machine, they compete for memory and stop together. The database, which holds the most sensitive data, is also as close to the internet as the web server. More load means a larger machine for everything.

## How it works
Split the running system into tiers. A tier is a group of machines or containers with one job. The usual three are presentation (a browser app and the server that delivers it), application (the API with the business rules) and data (the database). Requests go inward: the browser calls the application tier, and only the application tier may connect to the database. Network rules enforce this. Keep the first two tiers stateless, meaning that any copy can answer any request, so that you can add copies. The data tier is protected with a standby and backups. Tiers are not the same as layers.

## Fits when
- A web or mobile application with an API and a database, which is the common case
- Rules or customers demand that the database is in a separate network
- An existing application moves to the cloud with few changes

## Leave it out when
- One server with the application and a database on it carries the load, and restoring it from a backup is fast enough; start there
- A middle tier would only pass requests on to the database; leave that tier out
- The problem is unordered code; use layered-architecture, which needs no extra servers
- Teams must release their features alone; tiers do not give that, see modular-monolith or microservices

## Costs
- A new field often changes the page, the API and the table, so tiers do not make features independent
- Each tier adds network time and one more thing that can fail
- The database often remains the part that limits the load

## Instead of it
- [Serverless](serverless.md): Take it when load comes in short peaks and you do not want to run application servers.
- [Microservices](microservices.md): Take it when teams must release features alone. Tiers split by technical job, not by feature.
