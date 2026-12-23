# Keep each customer's data separate in one shared application

Serve many customers from one application and one shared set of tables, while making sure no request, background job or cached result can show one customer another customer's data.

## In short

**Usual way:** The common start is one database with shared tables, a customer id on every row, and a filter that the data layer adds to each query. We are fairly sure of this for products with many small customers, because it costs least, but we found no survey. Row-level security in the database is a useful second layer. You need separate databases when a contract, a law or a very large customer asks for it.

**Simpler option:** With few tables and one team, put tenant_id on every table and load every record through one helper that takes the tenant as a mandatory argument, such as get_in_tenant(id, tenant). Add a two-tenant test for each endpoint. Move to automatic scoping when you can no longer review every query by hand.

**Too much when:** Each customer already has a separate deployment or database with separate credentials. The application has one customer, or all of its data is public.

**Traps:**
- **A query on tenant data returns only rows of the current tenant.** tenant-isolation, its shared data layer. One endpoint forgets the filter, and a user who changes an id in the URL sees another customer's record.
- **The tenant used for the permission check is the same tenant used for the query.** tenant-isolation, its single resolved tenant. The check uses the user's current tenant while the query uses the URL. Users get random 403 errors, or pass the check for one customer and act on another.
- **If the tenant is unknown, no tenant data is returned.** A job or script that forgot to set the tenant silently processes every customer's rows, for example emailing one customer a report built from everyone's data.
- **Tenant context never survives into the next request on the same worker.** tenant-isolation, its guaranteed cleanup. After one request fails, the next user served by that thread sees the previous customer's data.

**Try first:** Create record R in tenant B. As a member of tenant A only, read, update and delete R by id through tenant A's URL and through tenant B's URL. Expect: Every call is refused and R is unchanged. Tenant A's URL gives the same "not found" answer as for an id that does not exist.

**Sources:**
- Azure Architecture Center, storage for multitenant solutions: "This approach provides the highest density of tenants to infrastructure, so it tends to come at the lowest financial cost of any approach." https://learn.microsoft.com/en-us/azure/architecture/guide/multitenant/approaches/storage-data
- GitHub, a very large platform for source code, 2021: Two users reported that they were signed in as somebody else. A new background thread kept data of an earlier request, and the web server reused the same object for the next one. So a session cookie went to the wrong person. GitHub removed the thread and signed out all users. https://github.blog/2021-03-18-how-we-found-and-fixed-a-rare-race-condition-in-our-session-handling/
- PostHog/posthog: The default query path filters by the current team, or raises when there is none. Cross-team access needs the explicit unscoped() call. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/models/scoping/manager.py#L212-L224
- zulip/zulip: An API key is accepted only on the host of its own realm, and only while both the user and the realm are active. Two kinds of internal localhost request skip the host check. https://github.com/zulip/zulip/blob/1759994e4382/zerver/decorator.py#L282-L312
- apache/superset: Rules for the viewer become SQL conditions. If a rule's template cannot be rendered, the query is rejected instead of running without the rule. https://github.com/apache/superset/blob/71b07d90228b/superset/connectors/sqla/models.py#L1291-L1322

## Fits when
- Many customers share the same tables, and rows carry a tenant id (team, realm, organisation).
- Users can belong to more than one tenant, so "who is asking" does not settle "which tenant".
- Many developers add queries, so one forgotten filter is a realistic mistake.
- Background jobs or shared caches handle data for several tenants.

## Too much when
- Each customer already has a separate deployment or database with separate credentials.
- The application has one customer, or all of its data is public.
- Contracts require physical separation. Shared tables cannot provide it; use separate databases instead.

## Simpler option
With few tables and one team, put tenant_id on every table and load every record through one helper that takes the tenant as a mandatory argument, such as get_in_tenant(id, tenant). Add a two-tenant test for each endpoint. Move to automatic scoping when you can no longer review every query by hand.

## What most teams do
The common start is one database with shared tables, a customer id on every row, and a filter that the data layer adds to each query. We are fairly sure of this for products with many small customers, because it costs least, but we found no survey. Row-level security in the database is a useful second layer. You need separate databases when a contract, a law or a very large customer asks for it.

**The examples below:** Zulip and PostHog follow the usual way with shared tables and an id for the organisation or team. Superset is special, because the people who run it write the row filters themselves.
- Azure Architecture Center, storage for multitenant solutions (official docs): "This approach provides the highest density of tenants to infrastructure, so it tends to come at the lowest financial cost of any approach." This says why many products start with one shared database. The page also lists its limits. https://learn.microsoft.com/en-us/azure/architecture/guide/multitenant/approaches/storage-data
- OWASP Multi-Tenant Security Cheat Sheet (guide): "For tenant-scoped operations, establish tenant context early in the request lifecycle (middleware/interceptor)." The known guide also sets the customer once at the start of a request, as this page advises. https://cheatsheetseries.owasp.org/cheatsheets/Multi_Tenant_Security_Cheat_Sheet.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **GitHub, a very large platform for source code, 2021:** Two users reported that they were signed in as somebody else. A new background thread kept data of an earlier request, and the web server reused the same object for the next one. So a session cookie went to the wrong person. GitHub removed the thread and signed out all users. "suddenly authenticated as another user" **For you:** Correct filters in queries are not enough. Data of one request must not live on in the process, so be careful with threads and global variables. https://github.blog/2021-03-18-how-we-found-and-fixed-a-rare-race-condition-in-our-session-handling/
- **Arkency, a consultancy for Rails, about one of its projects, 2020:** They gave each customer a separate group of tables in one PostgreSQL database. The choice of customer was a setting on the connection. The authors warn that PgBouncer, a connection pool, can then mix customers' data in transaction mode. They report no real case. Extensions and background jobs needed extra work too. "you can even unknowingly mix tenant's data" **For you:** Separate tables do not remove the risk, they move it to the connection. If you set the customer on a connection, check the mode of your pool and test it with two customers at once. https://blog.arkency.com/what-surprised-us-in-postgres-schema-multitenancy/
- **OpenAI, the company behind ChatGPT, 2023:** A bug in a cache library left an answer in a shared connection when a request was cancelled. The next request could receive it. Some users saw chat titles of others, and payment details of 1.2% of the active paying users may have been visible for nine hours. "what gets returned from the cache appears valid, even if it belongs to another user" **For you:** Store the customer id inside each cached value and compare it when you read. OpenAI added such a check afterwards. https://openai.com/index/march-20-chatgpt-outage/

## Patterns in it
- [Tenant Isolation](patterns/tenant-isolation.md): Work out the tenant once from the resource being addressed (URL, host or credential), check that the caller belongs to it, carry it through the request or job, and clear it afterwards. Apply the tenant filter to every read and write in one shared layer instead of in each endpoint.
- [Row-Level Security](patterns/row-level-security.md) (optional): Let the database apply the tenant filter itself, as a second layer that also covers raw SQL.
- [Fail Open or Fail Closed](patterns/fail-open-or-closed.md): Raise an error when the tenant is unknown, instead of running the query without a filter.
- [Middleware](patterns/middleware.md) (optional): Give all endpoints the same entry point for resolving the tenant and checking membership.
- [Cache-Aside](patterns/cache-aside.md) (optional): If results are cached, build the key from the tenant and every row filter that shaped the result.
- [Role-Based Access Control (RBAC)](patterns/rbac.md) (optional): Decide what a member may do inside the tenant, after the tenant boundary has been checked.
- [Task Queues](patterns/task-queues.md) (optional): Carry the tenant id as an explicit job argument, so that workers restore the scope.

## Related pages
- [Let support see what a customer sees](let-support-see-what-a-customer-sees.md)
- [Control what each user can do with roles](role-based-permissions.md)
- [Answer questions from your own documents, with sources](answer-questions-from-your-documents.md)
- [Rate-limit a public API](rate-limit-a-public-api.md)

## How it fits together
Our summary, not evidence.
1. Authenticate the caller.
2. Resolve the tenant from the URL, host or credential. Do not use the user's "last opened" tenant.
3. Check that the caller is an active member of that tenant. If not, stop before loading any data.
4. Put the tenant id in request-scoped context. If the tenant is set on the database connection, set it inside the transaction, because a pool can give the same connection to another customer's request.
5. Run queries through the scoped data layer, which adds the tenant filter or raises if no tenant is set.
6. On writes, set the tenant id from the context and never from the request body.
7. Look up any id supplied by the client (including foreign keys in a request body) inside the same tenant. Answer "not found" for ids in other tenants.
8. When caching, work out the tenant and the effective row filters once, then use the same values for the query and for the key. Store the tenant id inside the cached value too, and compare it when you read.
9. When queueing a job, pass the tenant id as an argument. On every attempt, including retries, the worker sets the scope again and checks that the tenant is still active.
10. Clear the context in a finally block, including when the request fails. Do not let threads or shared objects keep data of an earlier request.
11. Make cross-tenant queries use a separately named, searchable method, and review each use.

## What must stay true
- **A query on tenant data returns only rows of the current tenant.** tenant-isolation, its shared data layer. One endpoint forgets the filter, and a user who changes an id in the URL sees another customer's record.
- **The tenant used for the permission check is the same tenant used for the query.** tenant-isolation, its single resolved tenant. The check uses the user's current tenant while the query uses the URL. Users get random 403 errors, or pass the check for one customer and act on another.
- **If the tenant is unknown, no tenant data is returned.** A job or script that forgot to set the tenant silently processes every customer's rows, for example emailing one customer a report built from everyone's data.
- **Tenant context never survives into the next request on the same worker.** tenant-isolation, its guaranteed cleanup. After one request fails, the next user served by that thread sees the previous customer's data.
- **If results are cached, a cached result is reused only by viewers with the same tenant and the same effective row filters.** cache-aside with a complete key (applies only when results are cached). The query is filtered correctly, but the second customer to open a dashboard gets the first customer's cached numbers.

## Tests worth having
- **Guess another tenant's id:** Create record R in tenant B. As a member of tenant A only, read, update and delete R by id through tenant A's URL and through tenant B's URL. Expect: Every call is refused and R is unchanged. Tenant A's URL gives the same "not found" answer as for an id that does not exist.
- **Foreign key from another tenant:** As tenant A, create an object whose request body refers to an id owned by tenant B. Expect: Validation fails as if the id did not exist. No row links the two tenants.
- **Tenant switched in another tab:** As a user in tenants A and B, send requests to A's URL while a second tab changes the "current" tenant to B. Expect: Every response contains only A's data, and permissions are checked against A.
- **Context leak after a crash:** On a single worker thread, make a tenant A request raise an error halfway. Then run a query on that thread with no tenant set. Expect: The second query raises a missing-tenant error. It does not return A's rows.
- **Job without a tenant:** Run a background job that queries tenant data without setting the scope. Expect: The job fails with a clear error and reads no rows.
- **Shared cache with different filters:** Load the same chart as tenant A and then as tenant B with a warm cache. Change A's row filter and load it again as A before the cache expires. Expect: B never receives A's result, and A's second load uses the new filter.

## PostHog/posthog
Product analytics platform, run as a shared cloud service and self-hosted. A "team" is the tenant scope for most data. The code linked here is outside the ee/ directory, which has a separate licence. License: MIT.

**Limits of this example:** Automatic scoping is opt-in per model, and the project keeps a baseline list of models not yet moved over. The foreign-key check likewise protects only serializers that use the special field class. The project's own documentation calls the scoped manager defence in depth: raw SQL and Django's internal managers bypass it. Separate permission checks and URL-based filters therefore still matter. Some older routes also still derive the team from the user's current team.

**Code and documents:**
- The default query path filters by the current team, or raises when there is none. Cross-team access needs the explicit unscoped() call. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/models/scoping/manager.py#L212-L224
- Cleanup runs in a finally block. The comments explain the thread-reuse risk and why the team comes from the URL. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/api/routing.py#L334-L386
- The base view applies the URL's team or organisation filter after the endpoint's own filtering. The documented way around it is a method named "dangerously". https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/api/routing.py#L570-L596
- Foreign keys declared with this field class are looked up within the team. With no team in the serializer context, nothing matches. https://github.com/PostHog/posthog/blob/91bf421c3992/posthog/api/scoped_related_fields.py#L6-L20

**What the authors wrote** (the part after the quote is our reading):
- 2026-02-04 (pull request, closed without a merge on GitHub): "This is error-prone and doesn't prevent the vulnerability class fundamentally." The authors judged that remembering filters, helped by lint rules, was not enough. This proof of concept set the team in middleware from the authenticated user. It was closed without being merged, and the later design dropped that middleware. https://github.com/PostHog/posthog/pull/46874
- 2026-03-12 (pull request, merged): "In some cases we checked the user's "current" org, rather than the org they were directly acting on" A real mismatch between the tenant being checked and the tenant being acted on. The fix was paired with a lint rule against new cases. https://github.com/PostHog/posthog/pull/50899
- 2026-03-26 (pull request, merged): "silent fallback is exactly the bug class the framework prevents" The version that was merged removed the middleware default. Code must state its team or fail, which reverses the first design. https://github.com/PostHog/posthog/pull/52408
- 2026-05-07 (pull request, merged): "they'd raise `TeamScopeError` in any context without `team_scope` set (admin, shell, management commands, etc.)" Making the strict manager Django's default broke admin pages and other framework code. The authors gave Django an unscoped default manager and kept the explicit one strict. We read this as accepting a known gap to keep the framework working. https://github.com/PostHog/posthog/pull/58052

## zulip/zulip
Team chat server, run as a hosted service and self-hosted. One server can hold many organisations ("realms"), each on its own subdomain. License: Apache-2.0.

**Limits of this example:** Scoping is a convention: code calls access_* helpers that take the acting user, and ordinary ORM queries are not filtered automatically. A new query that skips the helpers has no automatic safety net. A few system bots are deliberately visible across realms, and the cache key for them ignores the realm. The API host check also skips certain internal requests from the server itself.

**Code and documents:**
- An API key is accepted only on the host of its own realm, and only while both the user and the realm are active. Two kinds of internal localhost request skip the host check. https://github.com/zulip/zulip/blob/1759994e4382/zerver/decorator.py#L282-L312
- Browser sessions get the same host and realm check. https://github.com/zulip/zulip/blob/1759994e4382/zerver/decorator.py#L484-L491
- A user id from the client is looked up inside the caller's realm. An id from another realm gives the same "No such user" error as a missing one. https://github.com/zulip/zulip/blob/1759994e4382/zerver/lib/users.py#L342-L360
- Cache keys for users found by email include the realm, because one email can exist in several realms. https://github.com/zulip/zulip/blob/1759994e4382/zerver/lib/cache.py#L1130-L1139

**What the authors wrote** (the part after the quote is our reading):
- 2016-09-28 (commit): "this enforcement is essential to catching bugs in the product and users' API scripts." The authors added the host check to every endpoint mainly to expose mistakes. They did not think the gap was a real security problem at the time. https://github.com/zulip/zulip/commit/b5b00e3a36e6
- 2017-11-27 (commit): "We would allow a user with a valid invitation for one realm to use it on a different realm instead." This was CVE-2017-0910. Requests were checked against the realm, but a stored invitation did not record which realm it was for. https://github.com/zulip/zulip/commit/985768b2fdcf
- 2022-05-04 (commit): "The "wrong subdomain" error leaks information that we shouldn't reveal." Even a helpful error can cross the tenant boundary, because it confirms that an account exists elsewhere. The login form now fails generically. https://github.com/zulip/zulip/commit/163910b765ed

## apache/superset
Business intelligence and dashboard platform from the Apache Software Foundation. Operators use row-level security (RLS) rules to show each customer different rows of a shared table. License: Apache-2.0.

**Limits of this example:** Superset has no built-in tenant object here. Operators write the filters, and a missing or wrong rule means unfiltered rows. get_rls_filters also returns no filters when there is no user in context, so this layer fails open and relies on other access checks. The filters are added by the application, not by the database.

**Code and documents:**
- Rules for the viewer become SQL conditions. If a rule's template cannot be rendered, the query is rejected instead of running without the rule. https://github.com/apache/superset/blob/71b07d90228b/superset/connectors/sqla/models.py#L1291-L1322
- The text of every rule on this dataset, including rules for embedded guests, is collected for the cache key. This is the text before template values are filled in. https://github.com/apache/superset/blob/71b07d90228b/superset/security/manager.py#L7645-L7654
- Chart results are cached under a key that includes those rules. The extra cache keys cover values used in templates and rules on tables inside a virtual dataset's SQL. https://github.com/apache/superset/blob/71b07d90228b/superset/common/query_context_processor.py#L1048-L1085

**What the authors wrote** (the part after the quote is our reading):
- 2019-11-30 (pull request, merged): "Many BI applications, particularly in multi-tenancy scenarios, require support for row-level security." Row filters were added with shared, multi-customer use in mind. https://github.com/apache/superset/pull/8699
- 2020-09-07 (commit): "ensuring cached visualizations aren't shown to the wrong user." Queries were filtered, but the search for per-user template values did not look inside the rules. Two users with the same templated rule could therefore share a cached result. https://github.com/apache/superset/commit/702cfe938f94
- 2022-03-10 (pull request, merged): "query data is cached, embedded dashboards show the same data to different user even with rls rule" The same kind of bug came back when embedded guests brought a second source of rules that the key did not know about. https://github.com/apache/superset/pull/19110
- 2023-09-08 (pull request, merged): "the user sees results based on the old RLS clause, ignoring the new clause." Keying on rule ids was not enough, because a rule can change while its id stays the same. The key now uses the rule text. https://github.com/apache/superset/pull/25229
- 2026-10-28 (pull request, merged): "the second viewer was served the first viewer's cached filter values." Six years after the first cache fix, other caches still missed rules on tables nested inside a dataset's SQL. Each cache needs its own two-viewer test. https://github.com/apache/superset/pull/45814

## Lessons
- Take the tenant from the thing being addressed, not from a user preference. PostHog first defaulted to the user's current team and removed that before merging the final design.
- Make a missing tenant an error, but plan for framework code that has no tenant. PostHog needed a separate, clearly named unscoped manager for it.
- Caches need as much care as queries. Superset repeatedly fixed results that were filtered correctly and then cached under an incomplete key.
- Put the content of the filter in the cache key, not only its id, so that editing a rule takes effect at once.
- Check the tenant at every entrance, including API keys, invitations and error messages. Zulip's linked commits closed these gaps separately, between 2016 and 2022.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/isolate-customer-data/
