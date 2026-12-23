# Survive a failing dependency

Keep your service answering when something it calls becomes slow, returns errors or disappears. Hide short faults, stop calling during long ones, and never make the outage worse.

## In short

**Usual way:** Most teams set a timeout, retry a few times with growing waits, and show an error or a reduced page. They take this from a library or the provider's client, and do not write it. Some libraries also add a circuit breaker by default, as .NET does. A shared retry budget and your own breaker are less common in our judgement, and are worth it when a slow dependency has already blocked unrelated requests.

**Simpler option:** Set a short timeout and return a fallback or a clear error. Add one retry with jitter for safe operations only. This covers most services. Add a breaker when waiting for timeouts still uses up your capacity.

**Too much when:** The call runs in a background job that can simply run again later. The dependency is in the same process or shares your fate, so there is nothing to isolate.

**Traps:**
- **One short fault does not cost the caller its answer.** Without retry, a single dropped connection sends the request to the fallback or an error, although a second attempt moments later would have worked.
- **No request waits longer than its deadline, whatever the dependency does.** Without timeout on both the attempt and the whole operation, a hung dependency holds requests open. Users see endless loading, then errors on pages that do not use the dependency.
- **Retries add only a bounded share of extra load.** Without retry-budget, three attempts at each of three layers can turn one call into 27. A short fault becomes a long outage because the dependency never gets room to recover.
- **Repeating a call never repeats its effect.** Without idempotent-operations, a timed-out payment that in fact succeeded is sent again and the customer is charged twice.

**Try first:** Accept connections but never answer, under normal traffic. Expect: Every request ends within its deadline, the breaker opens, and later requests take the fallback quickly.

**Sources:**
- .NET documentation, build resilient HTTP apps: "The default configuration chains five resilience strategies in the following order" https://learn.microsoft.com/en-us/dotnet/core/resilience/http-resilience
- GitHub, a site for hosting code, 2016: A short power problem restarted about a quarter of their servers. Redis stayed down, and application processes could not start without it. The site was unavailable for two hours and six minutes. They planned tests that start the application while outside systems are down. https://github.blog/news-insights/company-news/january-28th-incident-report/
- envoyproxy/envoy: A retry needs a retryable result, attempts left and room in the retry limit this proxy keeps for the upstream cluster and priority. Otherwise the failure is returned. https://github.com/envoyproxy/envoy/blob/016f3419e654/source/common/router/retry_state_impl.cc#L281-L316
- getsentry/sentry: The call has a timeout. Timeouts and 5xx responses count towards the breaker, other bad responses do not, and the default result is "no matches". https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/seer/similarity/similar_issues.py#L93-L144

## Fits when
- A request path calls a remote service, database or third-party API that can be slow or down.
- You can still give a useful answer, or a fast clear error, without that dependency.
- Many callers would retry at the same time when the dependency struggles.

## Too much when
- The call runs in a background job that can simply run again later.
- The dependency is in the same process or shares your fate, so there is nothing to isolate.
- Traffic is so low that a breaker never sees enough calls to judge.

## Simpler option
Set a short timeout and return a fallback or a clear error. Add one retry with jitter for safe operations only. This covers most services. Add a breaker when waiting for timeouts still uses up your capacity.

## What most teams do
Most teams set a timeout, retry a few times with growing waits, and show an error or a reduced page. They take this from a library or the provider's client, and do not write it. Some libraries also add a circuit breaker by default, as .NET does. A shared retry budget and your own breaker are less common in our judgement, and are worth it when a slow dependency has already blocked unrelated requests.

**The examples below:** Sentry's timeout, breaker and fallback in one application are closest to an ordinary service, but its limits are set for very high traffic. Envoy is a proxy for many services, so its budgets and removal of bad servers matter mostly in a large system.
- .NET documentation, build resilient HTTP apps (official docs): "The default configuration chains five resilience strategies in the following order" One call adds a concurrency limit, a total timeout, retries, a circuit breaker and a timeout per attempt. https://learn.microsoft.com/en-us/dotnet/core/resilience/http-resilience
- AWS Well-Architected Framework, control and limit retry calls (official docs): "Use exponential backoff to retry requests at progressively longer intervals between each retry." A large cloud provider recommends growing waits, random delay and a maximum number of retries. https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_mitigate_interaction_failure_limit_retries.html

## What teams reported
Written by the teams or people themselves. We checked the words, not the results.
- **GitHub, a site for hosting code, 2016:** A short power problem restarted about a quarter of their servers. Redis stayed down, and application processes could not start without it. The site was unavailable for two hours and six minutes. They planned tests that start the application while outside systems are down. "We had inadvertently added a hard dependency on our Redis cluster being available within the boot path of our application code." **For you:** Check the start of your application, not only its requests. Add one test that starts it while the cache and each optional service are unreachable. https://github.blog/news-insights/company-news/january-28th-incident-report/
- **Shopify, a platform for online shops, 2020:** Their breaker still wasted worker time, because each of 42 Redis servers was tested again and again with the full timeout. In their worked example, the settings needed 263% extra capacity in an outage. Other values, mainly a much shorter timeout for the test call, brought this to 4%. "a slightly misconfigured circuit is as bad as no circuit at all" **For you:** A breaker does not help by itself. If you add one, make its test call time out quickly, and try it with the dependency switched off. With one or two dependencies, short timeouts and a fallback are the better first step. https://shopify.engineering/circuit-breaker-misconfigured

Not found: A public report by a small company about a slow outside service that blocked its own application. We found only general articles, and one story that its author had combined from several cases.

## Patterns in it
- [Timeout](patterns/timeout.md): Bounds each attempt and the whole operation, including retries and backoff. Cancels the work, and passes the time left to the dependency where it can use it.
- [Retry](patterns/retry.md): Hides short faults with a few attempts, exponential backoff and jitter, for retryable errors only.
- [Retry Budget](patterns/retry-budget.md) (optional): Caps retries as a share of current traffic across all requests, not per request. Needed when many callers could repeat at once. Start with one retry in one layer.
- [Idempotent Operations](patterns/idempotent-operations.md): Makes a repeated attempt safe when the first one succeeded but its answer was lost.
- [Circuit Breaker](patterns/circuit-breaker.md) (optional): Stops calls after sustained failure, then tests recovery carefully before allowing full traffic. Needed when waiting for timeouts still uses up your capacity. Take the one of your platform or library before you write your own.
- [Bulkhead](patterns/bulkhead.md) (optional): Caps concurrent and waiting calls per dependency, so one slow dependency cannot take all capacity. Needed when one slow dependency can use up workers or connections that other work needs. A separate connection pool with a limit is often enough.
- [Graceful Degradation](patterns/graceful-degradation.md): Defines the answer given without the dependency, such as a default, stale data or a fast error.
- [Fail Open or Fail Closed](patterns/fail-open-or-closed.md) (optional): Decides what the breaker does when its own shared state store is unavailable.
- [Outlier Ejection](patterns/outlier-ejection.md) (optional): Removes a single bad instance from load balancing while healthy ones keep serving.

## Related pages
- [Keep an outside API from leaking into the code](wrap-a-third-party-api.md)
- [Send webhooks to customers' servers reliably and safely](send-webhooks-reliably.md)
- [Run background jobs with retries](background-jobs-with-retries.md)
- [Connect an application to a language model and keep the model replaceable](connect-an-app-to-language-models.md)

## How it fits together
Our summary, not evidence.
1. Set one deadline for the whole operation when the request arrives.
2. Ask the breaker. If it is open, go straight to the fallback.
3. Take a slot from this dependency's concurrency limit. If none is free, go to the fallback without waiting.
4. Call with a per-attempt timeout no longer than the time left. On timeout, cancel the call, not only the wait.
5. Record the result of each attempt for the breaker. Count timeouts and server errors, not the caller's own bad requests.
6. Retry only if the error is retryable, the operation is safe to repeat, time is left and the retry budget has room. Wait with jittered backoff first, then ask the breaker again.
7. Retry in one layer only, usually the one closest to the dependency. Retries in several layers multiply.
8. When attempts end, return the fallback or a clear error. Release the slot on every path, including errors and cancellation.
9. Test the fallback at full traffic before you need it. If it calls another service or database, that one gets the whole load at once. Send an alert when the breaker opens, because a good fallback hides the outage. Also test that the application can start while each dependency is down.
10. After a cooling-off time, let limited or closely watched traffic through. Close the breaker only after sustained success. Give this test call a much shorter timeout than normal calls, or the tests alone can use up your workers.

## What must stay true
- **One short fault does not cost the caller its answer.** Without retry, a single dropped connection sends the request to the fallback or an error, although a second attempt moments later would have worked.
- **No request waits longer than its deadline, whatever the dependency does.** Without timeout on both the attempt and the whole operation, a hung dependency holds requests open. Users see endless loading, then errors on pages that do not use the dependency.
- **Retries add only a bounded share of extra load.** Without retry-budget, three attempts at each of three layers can turn one call into 27. A short fault becomes a long outage because the dependency never gets room to recover.
- **Repeating a call never repeats its effect.** Without idempotent-operations, a timed-out payment that in fact succeeded is sent again and the customer is charged twice.
- **One bad dependency cannot use all of the caller's capacity.** Without bulkhead, all workers or connections wait on the slow dependency, and unrelated endpoints stop answering.
- **During a long outage, most requests skip the dependency.** Without circuit-breaker, every request pays the full timeout. The user sees a slow site for the whole outage, and the dependency restarts into full traffic.
- **Failure of an optional dependency does not fail the request.** Without graceful-degradation, the breaker only turns slow errors into fast errors. The user still loses the main result.

## Tests worth having
- **Dependency hangs:** Accept connections but never answer, under normal traffic. Expect: Every request ends within its deadline, the breaker opens, and later requests take the fallback quickly.
- **Retry storm:** Make the dependency fail every call at peak traffic and count the calls it receives. Expect: Total calls stay within normal traffic plus the retry budget.
- **Partial failure:** Make 95 percent of calls time out and 5 percent succeed. Expect: The breaker still opens and does not close on one lucky success.
- **Lost answer:** Let a write succeed, then drop the response so that the caller retries. Expect: The effect happens once.
- **Recovery:** Restore the dependency while many callers have open breakers. Expect: Traffic returns gradually, with no spike at one moment.
- **Breaker store down:** Stop the store that holds shared breaker state while the dependency is healthy. Expect: Calls continue, the error is logged, and no exception reaches the user.

## envoyproxy/envoy
Envoy, a network proxy used as an edge proxy and service mesh data plane. It applies these rules for the services behind it. License: Apache-2.0.

**Limits of this example:** Envoy's "circuit breaker" is a set of concurrency limits (a bulkhead), not a breaker that opens on error rate. The part that reacts to failure is outlier detection, which works per host and stops at a maximum ejected percentage. Retries need configuration, and Envoy cannot know whether an operation is safe to repeat. Without a configured budget, retries use a fixed limit. An optional admission control filter, not shown here, rejects requests by recent success rate and is closer to a classic breaker. The retry budget caps retries in flight, not the total number sent. Limits are counted in each proxy, not across the fleet. There is no business fallback; the client gets an error.

**Code and documents:**
- A retry needs a retryable result, attempts left and room in the retry limit this proxy keeps for the upstream cluster and priority. Otherwise the failure is returned. https://github.com/envoyproxy/envoy/blob/016f3419e654/source/common/router/retry_state_impl.cc#L281-L316
- The retry budget is a percentage of current or recent requests, with a small minimum so quiet services can still retry. https://github.com/envoyproxy/envoy/blob/016f3419e654/source/common/upstream/resource_manager_impl.h#L183-L212
- Unless hedging is on, a per-try timeout resets the attempt, reports the host to outlier detection, and then retries or returns a timeout. https://github.com/envoyproxy/envoy/blob/016f3419e654/source/common/router/router.cc#L1595-L1625
- The global timeout ends every attempt still in flight, then sends the client a timeout, or resets the response if it had already started. https://github.com/envoyproxy/envoy/blob/016f3419e654/source/common/router/router.cc#L1495-L1543
- A bad host is ejected for a growing time with optional jitter, but only while the ejected share stays within the maximum. An option allows one ejection regardless. https://github.com/envoyproxy/envoy/blob/016f3419e654/source/common/upstream/outlier_detection_impl.cc#L542-L598

**What the authors wrote** (the part after the quote is our reading):
- 2017-08-18 (issue): "If a host in a cluster starts returning 5xx the host will only be ejected once." The failure counter was not reset after ejection, so a host that stayed broken came back and was not ejected again until it had served a good response. Our lesson is that recovery needs as much testing as tripping. https://github.com/envoyproxy/envoy/issues/1491
- 2018-11-06 (pull request, merged): "ensures rate limited requests are not retried irrespective of other retry conditions set" A rate-limit rejection is a request to slow down. The authors stopped retrying responses that carry Envoy's own x-envoy-ratelimited header. A plain 429 without it is not covered. The same file as the first link lets a retry policy opt back in. https://github.com/envoyproxy/envoy/pull/4972
- 2019-11-19 (pull request, merged): "it allows one to think in terms of worst-case increases in traffic due to retries" The authors say a fixed limit can block retries that the system could handle. They added an optional budget as a percentage of active requests, plus a minimum. https://github.com/envoyproxy/envoy/pull/9069
- 2022-02-08 (pull request, merged): "This creates a 'connection storm' and overwhelms the redis-server." Thousands of proxies let the same host back in at once and overloaded it again. Random jitter was added to the ejection time, off by default. https://github.com/envoyproxy/envoy/pull/19869

## getsentry/sentry
Sentry, an error-monitoring platform. During event ingestion it asks a separate service (Seer) whether a new error resembles an existing group. License: FSL-1.1-ALv2.

**Limits of this example:** The licence is source-available and becomes Apache-2.0 after two years; it is not open source at first. The retry count for this call is an option that defaults to 0, so this example shows timeout, breaker and fallback, not retries. The breaker counts errors in a window by default here, not an error rate. The default limit is 33,250 errors in ten minutes, and a code comment says this in effect disables the breaker in smaller regions that set no value of their own. In recovery it allows all traffic with a stricter error limit, instead of a few probes. This call has a rate limit in front of it, but we did not find a per-dependency concurrency limit.

**Code and documents:**
- The call has a timeout. Timeouts and 5xx responses count towards the breaker, other bad responses do not, and the default result is "no matches". https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/seer/similarity/similar_issues.py#L93-L144
- The breaker is checked before the call is made. When it is open, the similarity check is skipped. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/grouping/ingest/seer.py#L251-L273
- Two Redis keys with different expiry times move the breaker from broken to recovery to normal without a background job. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/utils/circuit_breaker2.py#L583-L608
- If Redis cannot be read, the breaker allows traffic. https://github.com/getsentry/sentry/blob/3f59f736a653/src/sentry/utils/circuit_breaker2.py#L655-L689

**What the authors wrote** (the part after the quote is our reading):
- 2024-04-01 (commit): "If that request succeeds, the cache key will be cleared and we will resume making requests to Seer." The first breaker, built for a different Seer call (issue severity), counted consecutive failures and closed after a single success. https://github.com/getsentry/sentry/commit/03d50bd17845
- 2024-07-23 (commit): "a single request succeeding isn't in fact a good indicator that the service is working" The authors rejected their first design. An overloaded service that fails 95 percent of calls still succeeds sometimes, so they moved to errors per time window and a strict recovery phase. https://github.com/getsentry/sentry/commit/4ae109a8e98c
- 2026-11-03 (commit): "failed pipeline executions do not leak commands into subsequent calls" Breaker reads shared one Redis command object. After a failed connection, old commands stayed in it, and the next read got more answers than it expected and raised an error. Each call now has its own object. https://github.com/getsentry/sentry/commit/b36229d82612
- 2026-11-16 (commit): "In Seer similarity grouping that fails `save_event` and the event is lost." One Redis read in the breaker had no error handling. The safety device could lose the main result, so the authors made it allow traffic on error. https://github.com/getsentry/sentry/commit/303a746140bc
- 2026-11-16 (commit): "Callers run these while handling their own request, so a Redis error replaced their result." The same gap existed where errors and successes are recorded. Recording health must never change the answer. https://github.com/getsentry/sentry/commit/236f4a5fa1eb

## Lessons
- Do not close a breaker on one success. Sentry replaced that design because an overloaded service still succeeds sometimes.
- Limit retries across all requests, not only per request. Envoy added a share of traffic as an option beside its fixed number.
- Treat "slow down" answers differently from faults. Envoy stopped retrying responses that its rate limiter had marked.
- Plan the return to service. Envoy needed fixes for repeated ejection and for many clients returning at once.
- The breaker is also a dependency. Wrap every read and write of its state, and decide what happens when that fails.
- Names mislead. Check whether a "circuit breaker" reacts to errors or only caps concurrency. You usually need both.

Links checked on 2026-12-23. No person has reviewed this page yet.

Online: https://glak.dev/architectures/survive-a-failing-dependency/
