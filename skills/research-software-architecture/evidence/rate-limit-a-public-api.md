# Rate-limit a public API

Give each caller of a public API a fair, predictable quota that holds across all server instances, and tell callers over the quota when to come back. Decide what happens when the counter store itself fails.

## In short

**Usual way:** Most teams use the limiter in their framework, gateway or CDN, with a simple count per user or IP address and status 429. A shared cache such as Redis is the normal step when there are several servers. Many framework limiters are not exact, and this is usually acceptable. You need an exact shared count when the limit is sold to customers or protects something expensive.

**Simpler option:** Use the rate limiter built into your gateway, CDN or web server with an in-memory counter per instance. Set it to the global limit divided by the number of instances and accept the error. Move to a shared store only when that error matters. Widely used frameworks also accept a count that is not exact when calls arrive at the same moment.

**Too much when:** All callers are your own services and can be fixed directly. Cap concurrency instead. One instance serves the API and an approximate limit is enough.

**Traps:**
- **A caller cannot exceed the quota by sending requests at the same time.** Without atomic-read-modify-write, two requests both read 99 of 100 and both pass. The reverse also happens: a window expires between the read and the update, and a caller with quota left gets a 429.
- **The quota is the same whichever instance answers.** Without distributed-cache, each of N instances keeps its own count. Callers can get up to N times the quota, and see their remaining quota jump up and down.
- **Every counter expires.** Without atomic-read-modify-write covering count and expiry together, a crash between the two steps leaves a counter with no expiry. That caller stays blocked, or the store slowly fills up.
- **Different rules and different callers never share a counter by accident.** Without rate-limiting keys that include the rule and a verified identity, an office behind one IP shares one quota, or a short window resets the counter of a long one.

**Try first:** With a limit of 100, send 200 requests at once from one caller, inside one window, through at least two instances. Expect: Exactly 100 succeed and 100 get 429.

**Sources:**
- Django REST framework, throttling: "The built-in throttle implementations are open to race conditions, so under high concurrency they may allow a few extra requests through." https://www.django-rest-framework.org/api-guide/throttling/
- PostHog, a product analytics company, 2025: After an outage PostHog added a limit per IP address to its public feature flag API. About 97% of evaluation requests got a 429 reply for 72 minutes. There was no alert for 429 replies, and the limit had only been tested without the load balancer. https://posthog.com/handbook/company/post-mortems/2025-10-21-feature-flags-recurring-outages
- apache/apisix: One Lua script reads the time left, starts a window with its expiry, or increments. Redis runs it as one step and keeps the time. https://github.com/apache/apisix/blob/6779e3309d6b/apisix/plugins/limit-count/util.lua#L27-L36
- discourse/discourse: Two sliding-window Lua scripts that keep the last N timestamps and compare the oldest with the window. The second, used for the per-request limits, also records rejected calls. https://github.com/discourse/discourse/blob/61dedba3d907/lib/rate_limiter.rb#L79-L122

## Fits when
- Unknown or untrusted clients can call the API, and one of them can cost you real money or capacity.
- Several server instances serve the same callers, so counting in one process is not enough.
- Quotas are part of a plan, contract or abuse policy and must be explainable to the caller.

## Too much when
- All callers are your own services and can be fixed directly. Cap concurrency instead.
- One instance serves the API and an approximate limit is enough.
- The problem is total overload, not unfair callers. Use the shed-load-under-pressure composition.

## Simpler option
Use the rate limiter built into your gateway, CDN or web server with an in-memory counter per instance. Set it to the global limit divided by the number of instances and accept the error. Move to a shared store only when that error matters. Widely used frameworks also accept a count that is not exact when calls arrive at the same moment.

## What most teams do
Most teams use the limiter in their framework, gateway or CDN, with a simple count per user or IP address and status 429. A shared cache such as Redis is the normal step when there are several servers. Many framework limiters are not exact, and this is usually acceptable. You need an exact shared count when the limit is sold to customers or protects something expensive.

**The examples below:** Discourse, with Redis and a check in middleware, is close to the usual way, but its hand-written script is more than most teams need. APISIX is a gateway that you would install, not write.
- Django REST framework, throttling (official docs): "The built-in throttle implementations are open to race conditions, so under high concurrency they may allow a few extra requests through." A widely used framework accepts a count that is not exact and points this out. https://www.django-rest-framework.org/api-guide/throttling/
- Rails API, rate_limit (official docs): "Rate limits are by default unique to the ip address making the request" Rails includes a limiter that counts in its cache by IP address and answers with 429. https://api.rubyonrails.org/classes/ActionController/RateLimiting/ClassMethods.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **PostHog, a product analytics company, 2025:** After an outage PostHog added a limit per IP address to its public feature flag API. About 97% of evaluation requests got a 429 reply for 72 minutes. There was no alert for 429 replies, and the limit had only been tested without the load balancer. "saw all traffic as coming from a single IP (our load balancer) rather than actual client IPs" **For you:** Test a new limit behind your real load balancer, first only log what it would refuse, and set an alert on the number of 429 replies. https://posthog.com/handbook/company/post-mortems/2025-10-21-feature-flags-recurring-outages
- **GitHub, a code hosting company, 2021:** GitHub moved its counters from a shared cache to Redis. Then customers reported a reset time that changed by one second between replies, and refused requests whose headers said that the full quota was left. They fixed it by storing the reset time and by not asking the store a second time for the headers. "Memcached backend was shared by the rate limiter and other application caches which meant that, when it filled up, it would sometimes evict rate limiter data" **For you:** Do not keep counters in a cache that may delete them, and build the decision and the headers from the same answer. A small team does not need the sharding. https://github.blog/engineering/infrastructure/how-we-scaled-github-api-sharded-replicated-rate-limiter-redis/
- **Transloadit, a small company with an API for file processing, 2015:** A small change made the limiter refuse correct requests from 2.7% of customers for two hours. They raised the limits of these customers at once, fixed the bug, and added a phone alert for when two or more customers are limited at the same time. "The issue was caused by a minor improvement (or so we thought) to our rate limiter." **For you:** Several customers over the limit at the same moment often means that your limiter is wrong, so alert on that. https://transloadit.com/blog/2015/11/ratelimiter-outage-post-mortem/

## Patterns in it
- [Rate Limiting](patterns/rate-limiting.md): Defines the quota (key, count, window), decides allow or reject, and returns 429 with the wait time.
- [Atomic Read-Modify-Write](patterns/atomic-read-modify-write.md) (optional): Checks and updates the counter and its expiry in one indivisible step, for example a Redis Lua script. Without it, a few calls too many pass at the same moment. That is often acceptable for protection against abuse, but not for a paid quota.
- [Distributed Cache](patterns/distributed-cache.md) (optional): Holds the counters in one fast store that every instance shares, with expiry so idle keys disappear. Size it so that live counters are not evicted. Needed when several instances must share one limit.
- [Middleware](patterns/middleware.md): Runs the check before routing, database access and other expensive work.
- [Timeout](patterns/timeout.md): Bounds the call to the counter store, so a slow store cannot stall every API request.
- [Fail Open or Fail Closed](patterns/fail-open-or-closed.md): Makes an explicit choice, per route, to allow or reject when the counter store cannot answer.
- [Token Bucket](patterns/token-bucket.md) (optional): Replaces the window counter when short bursts should be allowed over a steady average rate.
- [API Gateway](patterns/api-gateway.md) (optional): Gives the check one home when many services share the same quota.
- [Content Delivery Network (CDN)](patterns/cdn.md): Can offer a simple built-in limit before a request reaches the application.
- [Reverse Proxy](patterns/reverse-proxy.md): Sets the header with the client address. The limit may use that address only if your own proxy wrote it.

## Related pages
- [Put nothing, a proxy, an API gateway or a backend per frontend between clients and services](choose-an-api-gateway-or-a-backend-per-frontend.md)
- [Show reports and dashboards without slowing the live application](reports-without-slowing-the-live-app.md)
- [Shed load under pressure](shed-load-under-pressure.md)
- [Keep each customer's data separate in one shared application](isolate-customer-data.md)

## How it fits together
Our summary, not evidence.
1. Take the request in middleware, before any expensive work.
2. Identify the caller cheaply, for example from a signed token or a cached key lookup. Put a coarse IP limit in front if this step needs a database.
3. Build the counter key from the rule id plus the caller identity. Use a verified user, tenant or API key id. Fall back to client IP only for anonymous calls.
4. Take the client IP from a header such as X-Forwarded-For only if your own proxy set it. Otherwise a caller writes a new address into each request and has no limit. For IPv6 count the /64 network, because one customer usually has a whole network of addresses.
5. Send one atomic operation, with a short timeout, that adds the request to the counter, sets the expiry if the window is new, and returns the count and time left.
6. If the count is within the limit, continue and return the remaining quota in headers.
7. If it is over the limit, return 429 with Retry-After and do no further work.
8. If the store fails or times out, apply the choice made for this route (allow or reject), then log it and raise a metric. Do not resend the increment, because the first one may have been counted.
9. Before enforcing a new limit, run it in warn-only mode and check whom it would reject.

## What must stay true
- **A caller cannot exceed the quota by sending requests at the same time.** Without atomic-read-modify-write, two requests both read 99 of 100 and both pass. The reverse also happens: a window expires between the read and the update, and a caller with quota left gets a 429.
- **The quota is the same whichever instance answers.** Without distributed-cache, each of N instances keeps its own count. Callers can get up to N times the quota, and see their remaining quota jump up and down.
- **Every counter expires.** Without atomic-read-modify-write covering count and expiry together, a crash between the two steps leaves a counter with no expiry. That caller stays blocked, or the store slowly fills up.
- **Different rules and different callers never share a counter by accident.** Without rate-limiting keys that include the rule and a verified identity, an office behind one IP shares one quota, or a short window resets the counter of a long one.
- **A rejected request costs far less than a served one.** Without middleware placed early, a flood of rejected requests still loads sessions and runs queries. The API slows down for everyone although the limiter reports that it works.
- **A counter store outage has a known, chosen effect.** Without timeout, a slow store makes every API call slow. Without fail-open-or-closed, whatever the client library throws decides, often a 500 for every caller.

## Tests worth having
- **Concurrent burst at the edge:** With a limit of 100, send 200 requests at once from one caller, inside one window, through at least two instances. Expect: Exactly 100 succeed and 100 get 429.
- **Window rollover:** Send steady traffic just under the limit across many window boundaries. Expect: No 429 at all, and every counter key has an expiry.
- **Counter store down, then slow:** Stop the store, then restart it with a delay longer than the timeout. Expect: Each route follows its documented choice within the timeout, and an alert fires.
- **Instance clock skew:** Move the clock of one instance forward by one window. Expect: Limits do not change, because the window uses the store's time or expiry.
- **Two rules, one identity:** Configure 1000 per second and 5 per hour so both keys resolve to the same value, then send requests across several seconds. Expect: The sixth request in the hour is rejected.
- **Invented address:** Exceed the anonymous limit while sending a different X-Forwarded-For value with every request. Expect: The requests are still counted together and get 429.
- **Client honours the wait:** Exceed the limit, wait for the Retry-After value, then send one request. Expect: The request succeeds.

## apache/apisix
Apache APISIX, an API gateway. The code is its limit-count plugin, which counts requests per key in local memory or Redis. License: Apache-2.0.

**Limits of this example:** The default policy is local, so each node counts alone unless you choose a Redis policy. The default rejection code is 503, not 429, and the plugin sends X-RateLimit headers rather than Retry-After. It fails closed by default: a Redis error returns 500 unless allow_degradation is on. Optional delayed sync trades accuracy for fewer Redis calls, and falls back to counting on each node when Redis fails. The default fixed window allows a burst on both sides of a boundary.

**Code and documents:**
- One Lua script reads the time left, starts a window with its expiry, or increments. Redis runs it as one step and keeps the time. https://github.com/apache/apisix/blob/6779e3309d6b/apisix/plugins/limit-count/util.lua#L27-L36
- A store error and a real rejection are returned as different results, so the caller can treat them differently. https://github.com/apache/apisix/blob/6779e3309d6b/apisix/plugins/limit-count/util.lua#L175-L203
- A rejection returns the configured code and headers. A store error is allowed or turned into a 500, by configuration. https://github.com/apache/apisix/blob/6779e3309d6b/apisix/plugins/limit-count/init.lua#L670-L691
- The key includes the route or service and the configuration version, plus the rule index when several rules are set. Keys in a shared group omit these parts. https://github.com/apache/apisix/blob/6779e3309d6b/apisix/plugins/limit-count/init.lua#L359-L393

**What the authors wrote** (the part after the quote is our reading):
- 2021-04-06 (pull request, merged): "Use redis's eval() to ensure atomic operations of ttl and incrby" The earlier code read the expiry and then incremented in separate Redis calls, with a lock inside each node. The authors say a few requests were wrongly rejected under high concurrency. They replaced both steps with one script. https://github.com/apache/apisix/pull/3991
- 2021-11-23 (issue): "when executing the code after get ttl, the key is very likely deleted" A user of an older version explains the wrong rejections. The counter expired between reading its time left and changing it, so the count started again from nothing, and this code read that as over the limit. The reported window was one second. A project member pointed to the script from the entry above. https://github.com/apache/apisix/issues/5588
- 2021-08-07 (pull request, merged): "we can auto allow requests to continue exec by enable degradation switch" The authors made the behaviour during a Redis timeout an operator's choice. Our interpretation is that no single default suits every route. https://github.com/apache/apisix/pull/4774
- 2026-05-26 (pull request, merged): "Fixed windows allow boundary bursts." Years later the authors added sliding windows, Redis failover and delayed sync as options. They named three problems, which were boundary bursts, a Redis round trip per request and Redis as a single point of failure. https://github.com/apache/apisix/pull/13443
- 2026-12-03 (pull request, merged): "two rules whose keys resolve to the same value for a request share one counter" A 1-second rule could keep resetting a 1-hour rule's counter, so the hourly quota did not hold. The fix adds the rule index to the key. https://github.com/apache/apisix/pull/14332

## discourse/discourse
Discourse, a forum platform. The code is its Redis rate limiter and the Rack middleware that applies it before the application runs. License: GPL-2.0-or-later.

**Limits of this example:** The timestamp comes from the application server, not Redis, so clock skew between servers still matters. Only the Redis read-only error is rescued in the limiter, which lets the request through. Other Redis errors are raised. Requests from private addresses skip the limit by default. The asset limit is checked before the request and recorded after it, so it is not atomic. Requests with API keys are still limited by IP, according to the 2021 commit below.

**Code and documents:**
- Two sliding-window Lua scripts that keep the last N timestamps and compare the oldest with the window. The second, used for the per-request limits, also records rejected calls. https://github.com/discourse/discourse/blob/61dedba3d907/lib/rate_limiter.rb#L79-L122
- Over the limit raises an error that carries the wait time. When Redis is read-only the error is swallowed and the request continues. https://github.com/discourse/discourse/blob/61dedba3d907/lib/rate_limiter.rb#L125-L143
- The middleware returns the rejection with the wait time and an error code before it calls the application. https://github.com/discourse/discourse/blob/61dedba3d907/lib/middleware/request_tracker.rb#L287-L317
- Two windows (10 and 60 seconds) are applied, and warn-only mode logs without blocking. https://github.com/discourse/discourse/blob/61dedba3d907/lib/middleware/request_tracker.rb#L508-L529

**What the authors wrote** (the part after the quote is our reading):
- 2013-05-25 (commit): "Switched the algorithm to use a circular buffer based on a redis list" The limiter moved from a counter with an expiry to a sliding window. The message gives no reason. We read the list capped at N entries as a way to bound memory per caller. https://github.com/discourse/discourse/commit/d5958f877984
- 2017-12-07 (commit): "load balanced servers do not share monotonic clock" Days earlier, a performance change moved the check into Lua but also switched to each server's monotonic clock. Those clocks have unrelated starting points, so shared counts were wrong. The authors went back to wall-clock time and changed the key prefix. https://github.com/discourse/discourse/commit/47c44356f867
- 2020-11-05 (commit): "we now also consider rate limited requests towards the limit" For the per-request limits, rejected calls now count too. A client that keeps hammering stays blocked until it slows down. https://github.com/discourse/discourse/commit/2686d14b9a47
- 2021-11-17 (commit): "This can be frustrating if there are multiple users using Discourse simultaneously while sharing the same IP address" One IP address can stand for a whole office. For users at or above a trust level, the authors put the user id in a signed, encrypted cookie so the limiter can identify the user without a database query. https://github.com/discourse/discourse/commit/b86127ad123c
- 2026-07-30 (commit): "health checks alone exceed the limit and every backend gets marked down with 429s" A counter shared by all backends also counted load balancer probes from public addresses, which grow with the number of backends. Health checks got their own key per backend. https://github.com/discourse/discourse/commit/d948d26d2522

## Lessons
- Put the count and its expiry in one atomic step. APISIX first tried separate calls with a per-node lock and wrongly rejected some requests.
- Choose one time source. Per-server monotonic clocks broke Discourse's shared counts. Letting the store own the expiry avoids the problem.
- Most later fixes are about the key, not the algorithm. Both projects had to separate callers, rules or probes that shared a counter.
- Decide what a store failure does before it happens, and let operators change it per route.
- Decide whether rejected requests count. Counting them punishes hammering, but a client that ignores Retry-After may never recover.

## What this does not show
The advice on forwarded addresses, IPv6 networks and warn-only checks before a new limit is our own, and so are the failure tests. We read the code and did not run it. No example measures how much load a limit removes.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/rate-limit-a-public-api/
