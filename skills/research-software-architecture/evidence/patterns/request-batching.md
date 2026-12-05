# Request Batching

Collect individual data requests within a brief execution window and dispatch them as a single batched operation, reducing round trips and solving the N+1 query problem.

Also called: DataLoader, N+1 Queries, Batch Function, DataLoader Pattern, N+1 Query Prevention, Batch Loading

## Problem
Applications that resolve data through nested or iterative lookups issue one request per item, creating the N+1 query problem. A query returning ten parent entities triggers ten individual child lookups, each requiring a separate network round trip to the data store or downstream service.

## How it works
Intercept individual data requests and accumulate them within a collection window, typically a single event loop tick, a breadth-first tree level, or a configurable time window. Once the window closes, invoke a batch function that receives all collected keys as a single array and returns corresponding results. The batch function translates the key array into one database query using an IN clause or one API call with multiple entity identifiers. Results are mapped back to their original callers by maintaining strict positional correspondence between input keys and output values.

## Fits when
- GraphQL resolvers that fetch related entities per item in a list exhibiting the classic N+1 scenario
- ORM lazy-loading patterns where iterating over a collection triggers per-item database queries
- Microservice-to-microservice calls where a service resolves references for a batch of parent entities
- REST API composition where a client or BFF calls the same downstream endpoint with different identifiers

## Leave it out when
- Real-time streaming where each event must be processed immediately without collection delay
- Single-item lookups where batching overhead exceeds the cost of a direct fetch
- Fire-and-forget writes that do not return results since batching writes has different semantics and failure modes
- Latency-critical paths where even a single event-loop tick of delay is unacceptable

## Costs
- Collection window adds latency to individual requests because the first item waits for the window to close before processing begins
- Batch function must maintain strict positional key-result mapping; violations cause silent data corruption across unrelated items
- Per-request scoping confines cache benefits to a single request with no cross-request sharing without an additional caching layer
- Large batch sizes increase memory consumption and may exceed database parameter limits such as PostgreSQL IN clause bounds
