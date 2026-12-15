# Model Gateway (LLM Gateway)

Centralize access to multiple LLM providers behind a unified proxy that enforces governance, routes requests intelligently, and tracks cost across all model interactions.

Also called: LLM Gateway, AI Gateway, LLM Proxy, Model Proxy, GenAI Gateway

## Problem
Organizations adopting large language models rapidly encounter a multi-provider integration problem. Each provider exposes a distinct API surface with unique authentication schemes, request and response formats, rate limits, and pricing models.

## How it works
Introduce a dedicated gateway service that intercepts every LLM request from application code before it reaches any model provider. The gateway normalizes inbound requests into a canonical format, applies policy checks including authentication, rate limiting, prompt validation, and PII redaction, then routes the request to the optimal provider based on configurable criteria such as cost, latency, model capability, geographic data residency, or current availability.

## Fits when
- Multiple teams or applications consume LLMs from two or more providers and coordination costs are growing
- Enterprise compliance requirements mandate centralized audit trails, PII redaction, or prompt governance
- LLM API spend exceeds thresholds where per-request cost attribution and budget enforcement become valuable
- High availability requirements demand automatic failover and retry logic across providers

## Leave it out when
- A single application calls a single LLM provider with no governance or cost-tracking requirements
- The project is an isolated experiment or prototype where provider abstraction overhead is unjustified
- Ultra-low-latency paths where even a few milliseconds of additional overhead are unacceptable and reliability can be handled at the client
- The gateway would introduce more complexity than the direct integration it replaces

## Costs
- Introduces a potential single point of failure that affects every LLM-consuming application unless the gateway itself is deployed with high availability
- Adds network latency to every request, typically around three to four milliseconds overhead in optimized implementations
- Increases operational surface area because the gateway requires its own monitoring, deployment pipelines, scaling, and incident response
- May lag behind provider-specific features since new model capabilities or streaming protocols require gateway updates before applications can use them
