# Schema per Tenant

Keep the tables of each customer in a separate schema of one shared database, so queries need no customer filter and each customer can be handled alone.

Also called: Separate Schemas, Tenant Schemas, PostgreSQL Schema Multi-Tenancy, Shared Database, Separate Schemas, Bridge Model

## In a real project: onyx-dot-app/onyx
Search and chat over company documents, offered as a cloud service and self-hosted.

- What it does: In the cloud, each customer has a schema with a generated name. The database session writes this name into the queries.
- Limits: The project can now also spread customers over several databases and copy a ready schema for new ones. A small product does not need this.
- The schema is set once for the connection, and the queries do not name it. https://github.com/onyx-dot-app/onyx/blob/079fb95bb5e1/backend/onyx/db/engine/sql_engine.py#L545-L549
- Reading the version of all schemas in one query stopped working at this number. https://github.com/onyx-dot-app/onyx/blob/079fb95bb5e1/backend/onyx/db/engine/tenant_utils.py#L53-L57
- 2026-10-02 (pull request, merged): "A new cloud tenant replays all 446 migrations against an empty schema, about 90 seconds" Creating a customer became slow as migrations grew. The same text names this as the reason for an outage. https://github.com/onyx-dot-app/onyx/pull/15278
- 2026-11-11 (pull request, merged): "The FROM and JOIN tables do not get the tenant schema from `schema_translate_map`." One unusual query missed the schema name and failed for cloud customers. Test such queries with a tenant schema. https://github.com/onyx-dot-app/onyx/pull/17650

## In a real project: goauthentik/authentik
Self-hosted login server for companies.

- What it does: It had an optional mode with one schema for each additional tenant, and removed it. Now each tenant gets its own installation.
- Limits: This was a preview feature of a product that customers run themselves, so separate installations are easier than for a shared cloud service.
- The upgrade stops while additional tenant schemas exist, and the page explains how to move them out. https://github.com/goauthentik/authentik/blob/17879f123eaf/website/docs/sys-mgmt/tenant-extraction.mdx#L7-L9
- 2026-06-17 (pull request, closed without a merge on GitHub): "Too hard for us to use it for any kind of real world application." The reason given in a first attempt that was not merged. A later pull request, 26171, made the change. https://github.com/goauthentik/authentik/pull/23164

## Problem
One application serves many companies (tenants). With shared tables, each query needs a filter for the tenant, and one forgotten filter shows data of another company. A database for each tenant separates them well, but costs more and is a lot to run for hundreds of small customers.

## How it works
A schema is a named group of tables inside a PostgreSQL database. Create one for each tenant with the same tables, and one common schema for the list of tenants and shared data. At the start of a request, find the tenant from the verified login or host name, and tell the database session which schema to use, for example with search_path or through the table names that the library writes. The queries stay as they are. If a connection pool gives connections to other requests, set the schema inside every transaction with SET LOCAL, so it cannot stay for the next tenant.

## Fits when
- Tens to a few hundred business customers who ask for separation, or need their own export or restore
- An application written for one customer must serve several with few changes to its queries

## Leave it out when
- A new product with many small customers; use shared tables with a tenant column and row-level-security
- A contract asks for separate servers, keys or regions; use a database for each of these customers
- Many thousands of tenants, or frequent schema changes

## Costs
- Migration time grows with the number of tenants, and failures leave mixed versions
- Tenants still share one server, so one heavy customer slows the others
- Reports over all tenants are difficult

## Instead of it
- [Row-Level Security](row-level-security.md): Take it with shared tables when there are many small customers, because a schema change then runs once.

## Special form of
- [Tenant Isolation](tenant-isolation.md): It is one way to separate customers, between shared tables and a database for each.
