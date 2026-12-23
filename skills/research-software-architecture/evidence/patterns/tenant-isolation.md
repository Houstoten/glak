# Tenant Isolation

Limit every access to the resources of one verified tenant, enforced below the application code, so that a forgotten filter returns nothing instead of another customer's data.

Also called: Multi-Tenant Data Isolation, Silo, Pool and Bridge Models, Row-Level Tenancy

## Problem
Customers of a multi-tenant system share code, databases, caches, queues and storage. Login and roles do not separate them: a user can be authenticated, hold the right role, and still read another tenant's record by changing an ID.

## How it works
Establish the tenant once at the entry point, from a verified identity and a current membership, and treat any tenant ID sent by the client only as a selection to be checked. Carry that context explicitly into queries, cache keys, object paths, messages and jobs. Then enforce it at a layer that ordinary code cannot skip. Choose the boundary for each kind of data: a silo (own database, account or stack), a pool (shared tables with row-level security), or a bridge that mixes them, for example a pool for most tenants and silos for regulated ones.

## Fits when
- One deployment stores data for several customers who must not see each other's data
- Contracts or regulation ask for proof of separation, a data region or a key for each customer
- Many teams, reports and jobs add queries, and nobody can review every one for a tenant filter

## Leave it out when
- Each customer already runs a fully separate installation with its own credentials
- The groups are teams in one organization that may see each other's data; use rbac

## Costs
- Policies, composite keys and context passing add work to every table, job and cache
- Silos multiply migrations, monitoring and cost by the number of tenants
- Restoring one tenant from a shared backup needs a selective copy
- Row-level policies change query plans, so indexes usually need to start with the tenant ID
