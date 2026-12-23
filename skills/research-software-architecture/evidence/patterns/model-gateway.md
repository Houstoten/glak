# Model Gateway (LLM Gateway)

Centralize access to multiple LLM providers behind a unified proxy that enforces governance, routes requests intelligently, and tracks cost across all model interactions.

Also called: LLM Gateway, AI Gateway, LLM Proxy, Model Proxy, GenAI Gateway

## Seen in these pages
- [Connect an application to a language model and keep the model replaceable](../connect-an-app-to-language-models.md): Shares keys, budgets and logs between several applications.
- [Keep parallel jobs, their data and their costs apart](../keep-parallel-jobs-and-their-costs-apart.md): One place that all model calls pass through, so that no attempt is missed. LiteLLM is such a proxy, but one function in your code is enough.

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

## Instead of it
- [GGUF Quantization](gguf-quantization.md): Package an LLM as a single quantized binary file consumable by llama.cpp-class runtimes so it fits on CPU, Apple Silicon, and consumer GPUs without losing meaningful quality.

## Special form of
- [API Gateway](api-gateway.md): Provide a unified entry point that routes, aggregates, and secures client requests to backend microservices, decoupling consumers from internal service topology and protocol details.

## Often used together in the pages
[Audit Log](audit-log.md), [Agent Evaluation](agent-evaluation.md), [Guardrails](guardrails.md), [LLM as Judge](llm-as-judge.md), [Prompt Versioning](prompt-versioning.md), [Self-Correction Loop](self-correction-loop.md)
