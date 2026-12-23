# Stale-While-Revalidate

For a limited time after a cache entry stops being fresh, return it at once and refresh it in the background, so that callers rarely wait for the source.

Also called: SWR, Background Cache Refresh, Serve Stale and Refresh

## Seen in these pages
- [Choose where frontend state lives, and whether you need a state library](../choose-where-frontend-state-lives.md): Shows the saved copy at once and gets a fresh one in the background.

## Problem
With one TTL, an entry is either usable or gone. The request that arrives after expiry waits for the full rebuild. A longer TTL makes this rarer but makes all data older. For much content a slightly old answer now is better than a current answer later, but a plain TTL cannot say how old is still acceptable.

## How it works
Give each entry two limits. Until the first, it is fresh and returned as it is. Between the first and the second, it is returned immediately and one background refresh starts. After the second, it must not be used, and the caller waits for the source as on a normal miss. The two periods together are the oldest answer a user can get from this cache, so choose the sum first. Allow only one refresh per entry at a time. If a refresh fails, keep the old entry and its original limits; do not extend them. A refresh must not overwrite a newer value or undo a purge.

## Fits when
- Slightly old data is acceptable and latency matters, such as catalogues, articles, feeds, dashboards and public configuration
- Entries are requested often enough that a request usually falls inside the stale period

## Leave it out when
- An old answer is wrong and not merely late, such as permissions, balances, stock at checkout or one-time tokens
- Users must see their own change at once and the caching layer cannot be bypassed or purged for them

## Costs
- The request that discovers staleness still gets the old value; only later ones benefit
- Entries requested less often than the stale period still cause blocking misses

## Needs
- [Caching](caching.md): Store copies of frequently accessed data in fast-access memory to reduce latency, decrease backend load, and improve throughput for read-heavy workloads.

## Often used together in the pages
[Optimistic UI Updates](optimistic-ui-updates.md), [Component-Based Architecture](component-based-architecture.md), [Redux (Centralized Store)](redux.md), [Unidirectional Data Flow](unidirectional-data-flow.md), [Cache Invalidation](cache-invalidation.md)
