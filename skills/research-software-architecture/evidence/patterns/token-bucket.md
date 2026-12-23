# Token Bucket

Regulate request throughput by maintaining a bucket of tokens replenished at a fixed rate, allowing controlled bursts up to bucket capacity while enforcing a long-term average rate limit.

Also called: Token Bucket Algorithm, Token Bucket Rate Limiter, Burst-Tolerant Rate Limiter

## Seen in these pages
- [Rate-limit a public API](../rate-limit-a-public-api.md): Replaces the window counter when short bursts should be allowed over a steady average rate.

## Problem
APIs and network services face variable traffic that oscillates between idle periods and sudden spikes. A strict constant-rate limiter rejects legitimate burst traffic even when the system has spare capacity, degrading user experience during short-lived demand peaks.

## How it works
Maintain a logical bucket per client (or per resource, per endpoint, or per tenant) with a fixed maximum capacity representing the burst limit. Tokens are added to the bucket at a constant refill rate representing the sustained throughput limit. When a request arrives, the algorithm checks whether the bucket contains at least one token; if so, it removes one token and allows the request; if the bucket is empty, it rejects the request with an HTTP 429 response including Retry-After and X-RateLimit headers.

## Fits when
- Public-facing APIs that experience bursty traffic patterns and need to allow short spikes while enforcing average throughput
- API gateways and reverse proxies that require per-client or per-tenant rate limiting with burst tolerance
- Cloud services enforcing usage quotas with tiered subscription plans (free, pro, enterprise)
- LLM and AI service gateways limiting both request count and token consumption per consumer

## Leave it out when
- When strict constant-rate output smoothing is required (use leaky bucket instead)
- When precise per-second accuracy matters more than burst tolerance (use sliding window counter)
- Internal service-to-service calls within a trusted network with predictable, low-volume traffic
- Single-instance deployments where a simple in-memory counter is sufficient

## Costs
- Burst tolerance can temporarily allow traffic rates well above the sustained average, which may overload fragile backends
- Distributed deployments require a shared atomic store (Redis, Memcached) adding an infrastructure dependency and network hop per request
- Counter drift in distributed stores can allow brief over-quota bursts across multiple service instances before synchronization catches up
- Tuning bucket capacity and refill rate requires empirical analysis of actual traffic patterns — misconfigured values either reject legitimate traffic or fail to protect backends

## Special form of
- [Rate Limiting](rate-limiting.md): Control the frequency of client requests to a service within a time window, protecting infrastructure from overload, abuse, and resource exhaustion while ensuring fair access across consumers.

## Often used together in the pages
[Middleware](middleware.md), [Content Delivery Network (CDN)](cdn.md), [Distributed Cache](distributed-cache.md), [Reverse Proxy](reverse-proxy.md), [Timeout](timeout.md), [Atomic Read-Modify-Write](atomic-read-modify-write.md)
