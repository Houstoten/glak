# Retry Budget

Cap retries as a small share of all current calls to a dependency, so retries hide rare faults but cannot multiply load during an outage.

Also called: Retry Throttling, Adaptive Retry, Retry Token Bucket

## Seen in these pages
- [Survive a failing dependency](../survive-a-failing-dependency.md): Caps retries as a share of current traffic across all requests, not per request. Needed when many callers could repeat at once. Start with one retry in one layer.

## Problem
A limit of three attempts per request looks modest, but it applies to every request at once. When a dependency starts to fail, all callers use all their attempts and load on it approaches three times normal, just when it has the least capacity. If three layers each make three attempts, one user call can become 27.

## How it works
Keep one shared account per dependency in each client process. Every first attempt pays in a fraction of a token, such as 0.1. Every retry must take a whole token. When the account is empty, return the original error at once and do not wait for a token. Retries are then about 10 percent of traffic at most, however many requests fail. Add a small steady allowance so that quiet clients can still retry, and cap the balance so that hours of success cannot pay for a storm. Keep the attempt limit per request, backoff and jitter as well; the budget adds the limit they lack, across requests.

## Fits when
- Many concurrent requests retry calls to the same service, database or API
- Retries exist in more than one layer, or in clients that you cannot coordinate
- Hedged requests are used; let them draw on the same budget

## Leave it out when
- The client or service mesh already has a budget; configure that one and turn off other retry layers
- A command-line tool or a cron job makes a few calls; an attempt limit with backoff is enough
- Durable background jobs retry over hours; use the delays and dead-letter rules of task-queues, and limit concurrency

## Costs
- When the failure rate is above the ratio, some requests fail that another attempt might have saved
- With many small or short-lived clients, the starting balance and steady allowance add up to a large total

## Instead of it
- [Circuit Breaker](circuit-breaker.md): Calls should stop completely for a while.

## Special form of
- [Retry](retry.md): It limits repeats as a share of all calls.

## Often used together in the pages
[Bulkhead](bulkhead.md), [Circuit Breaker](circuit-breaker.md), [Graceful Degradation](graceful-degradation.md), [Outlier Ejection](outlier-ejection.md), [Retry](retry.md), [Timeout](timeout.md)
