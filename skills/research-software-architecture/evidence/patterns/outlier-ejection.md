# Outlier Ejection

Watch real traffic to each instance and take one that does clearly worse than its peers out of load balancing for a limited time.

Also called: Outlier Detection, Passive Health Checking, Per-Endpoint Circuit Breaking, Failure Accrual

## Seen in these pages
- [Survive a failing dependency](../survive-a-failing-dependency.md): Removes a single bad instance from load balancing while healthy ones keep serving.

## Problem
One of twenty instances has a bad disk, a stuck connection pool or a broken deployment. Its health endpoint still answers 200, so the load balancer keeps using it and about one call in twenty fails. It can be worse than that: an instance that fails at once always looks idle, so a least-loaded balancer sends it even more traffic.

## How it works
In the load balancer or client, count successes and failures for each instance over a short interval. Eject an instance when it has had enough requests to judge and is clearly worse than the others, or has failed many times in a row. Stop choosing it for a base time that grows with each repeated ejection, up to a maximum, and add jitter to its return. Limit the share of instances that may be out at once. If most instances fail together, the cause is shared, and removing them would only overload the rest. Clear the counters when an instance returns, so that it is judged on new results.

## Fits when
- Several interchangeable instances serve the same requests, and the caller or its proxy chooses between them

## Leave it out when
- There is one address, such as a virtual IP or a managed load balancer; you cannot see or avoid single instances
- Instances are not interchangeable, as with shards or a primary; ejection makes that data unavailable, so use failover
- Only two or three instances run, or traffic is very low; use health-check and retry on another instance

## Costs
- Lowers capacity, and with a high limit can turn overload into an outage

## Instead of it
- [Health Check](health-check.md): The server can tell by itself that it is not ready.

## Often used together in the pages
[Bulkhead](bulkhead.md), [Circuit Breaker](circuit-breaker.md), [Graceful Degradation](graceful-degradation.md), [Retry Budget](retry-budget.md), [Retry](retry.md), [Timeout](timeout.md)
