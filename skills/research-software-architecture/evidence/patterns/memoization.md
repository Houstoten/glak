# Memoization

Cache the return values of pure functions keyed by their input arguments so repeated calls with identical inputs return instantly without recomputation.

Also called: Function Caching, Result Caching, Tabulation, Function Memoization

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
