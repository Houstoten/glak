# Memoization

Cache the return values of pure functions keyed by their input arguments so repeated calls with identical inputs return instantly without recomputation.

Also called: Function Caching, Result Caching, Tabulation, Function Memoization

## Seen in these pages
- [Animate a web page without slowing it down](../animate-a-web-page-without-slowing-it.md): Draws repeated shapes or letters once, and copies the finished picture on each frame.

## In a real project: django/django
Django, a web framework for Python.

- What it does: Building the table of all URL patterns is slow, so the function that builds it is cached by its argument. Later calls in the same process get the same object.
- Limits: The cache has no size limit or time limit. That is fine for a few URL configurations, but not for arguments that come from users.
- The default is filled in first, and only then is the cached function called. https://github.com/django/django/blob/bb4be85f88aa/django/urls/resolvers.py#L108-L116
- There is one function that clears these caches. The tests need it when settings change. https://github.com/django/django/blob/bb4be85f88aa/django/urls/base.py#L114-L117
- 2019-07-03 (commit): "should return the same cached object." Calling with no argument and with the default value made two cache entries for the same thing. Bring arguments to one form before the cache. https://github.com/django/django/commit/54dcfbc36780

## Problem
Applications frequently invoke computationally expensive functions with the same arguments across request cycles, recursive call trees, or render passes. Each redundant invocation wastes CPU cycles, increases latency, and degrades throughput.

## How it works
Wrap the target function in a memoization layer that maintains an argument-to- result cache. Before executing the original function, the wrapper serializes the incoming arguments into a cache key and looks up the result map. On a cache hit, the stored result is returned immediately in O(1) time without invoking the underlying function. On a cache miss, the function executes normally, and its return value is stored in the cache under the computed key before being returned to the caller.

## Fits when
- Pure functions with high computational cost that are called repeatedly with the same arguments
- Recursive algorithms exhibiting overlapping subproblems (dynamic programming via top-down memoization)
- React components that receive stable props from frequently re-rendering parents
- Backend services calling rate-limited or high-latency external APIs with cacheable responses

## Leave it out when
- Functions with side effects (I/O writes, logging mutations, event publishing) where skipping execution changes system behavior
- Functions whose output depends on external mutable state (current time, random values, database writes by other processes)
- Extremely cheap functions where the overhead of key serialization and cache lookup exceeds the computation cost
- High-cardinality argument spaces where nearly every call uses unique arguments, resulting in near-zero cache hit rate and wasted memory

## Costs
- Each cached result consumes memory; unbounded caches can cause memory exhaustion under high-cardinality argument spaces
- Memoization is only correct for pure functions — applying it to functions with side effects, mutable state dependencies, or non-deterministic outputs produces stale or incorrect results
- Serializing complex or deeply nested arguments into cache keys introduces overhead that can negate performance gains for cheap functions
- Cache entries for functions whose underlying data changes become stale, requiring TTL or explicit invalidation to maintain correctness

## Instead of it
- [Distributed Cache](distributed-cache.md): Take a shared cache when several servers need the same result, or when it must survive a restart.
- [Context Caching](context-caching.md): Cache pre-computed attention KV tensors from repeated prompt prefixes so subsequent LLM requests skip redundant computation, reducing API cost and time-to-first-token latency.
- [Cache-Aside](cache-aside.md): Reduce data store load and read latency by having the application check a cache before querying the persistent store, populating the cache on misses and invalidating it on writes.
- [Read-Through Cache](read-through-cache.md): Delegate data retrieval on cache misses to the cache itself via a loader component, so the application always reads from the cache without managing population logic.

## Special form of
- [Caching](caching.md): Store copies of frequently accessed data in fast-access memory to reduce latency, decrease backend load, and improve throughput for read-heavy workloads.

## Often used together in the pages
[Event Loop](event-loop.md), [Finite State Machine](finite-state-machine.md), [Fixed Time Step](fixed-time-step.md), [Observer](observer.md), [End-to-End Testing](end-to-end-testing.md), [Metrics Collection](metrics-collection.md)
